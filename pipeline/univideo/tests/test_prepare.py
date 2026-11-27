import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from types import SimpleNamespace

HERE = Path(__file__).resolve().parents[1]


def load_module(name):
    path = HERE / f"{name}.py"
    assert path.is_file(), f"missing implementation: {path.name}"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


class PreparationTests(unittest.TestCase):
    def test_exact_casting_and_padding(self):
        prepare = load_module("prepare")
        rows = prepare.read_shots(HERE.parent / "rented/shots_full.csv")
        self.assertEqual([(s["name"], s["who"], s["first_frame"], s["last_frame"],
                           s["source_frames"], s["model_frames"], s["tail_padding"])
                          for s in rows],
                         [("s01_him", "him", 0, 46, 47, 49, 2),
                          ("s02_her", "her", 47, 75, 29, 29, 0)])

    def test_help_needs_no_gpu_or_inputs(self):
        result = subprocess.run([sys.executable, str(HERE / "prepare.py"), "--help"],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("--output-dir", result.stdout)

    def test_single_person_prompts_keep_full_outfits(self):
        prepare = load_module("prepare")
        text = prepare.DEFAULT_PROMPT.read_text()
        him, her = prepare.make_prompt(text, "him"), prepare.make_prompt(text, "her")
        self.assertIn("black leather shoes", him)
        self.assertIn("small black handbag", her)
        self.assertNotIn("her_reference", him)
        self.assertNotIn("him_reference", her)
        self.assertIn("source shot", him)
        self.assertIn("white studio background", her)

    def test_adapter_kwargs_keep_original_then_crop_and_exact_model_frames(self):
        render = load_module("render")
        prepare = load_module("prepare")
        original, crop = object(), object()
        shot = dict(prepare.read_shots(prepare.DEFAULT_SHOTS)[0],
                    video="s01_him/input.mp4", prompt="one person")
        kwargs = render.pipeline_kwargs(Path("/portable/job"),
                                        {"settings": prepare.SETTINGS, "negative_prompt": "bad"}, shot, [original, crop])
        self.assertEqual(kwargs["ref_images"], [[original, crop]])
        self.assertEqual(kwargs["task"], "i+v2v_edit")
        self.assertEqual(kwargs["num_frames"], 49)
        self.assertEqual(kwargs["fps"], 24)
        self.assertEqual(kwargs["cond_video_path"], "/portable/job/s01_him/input.mp4")
        self.assertEqual(kwargs["guidance_scale"], 7)

    def test_checkpoint_requires_all_parameter_names_and_shapes(self):
        render = load_module("render")
        params = {"weight": SimpleNamespace(shape=(2, 3))}
        render.validate_parameter_shapes(params, {"weight": SimpleNamespace(shape=(2, 3))}, {"buffer"})
        for state in ({}, {"weight": SimpleNamespace(shape=(3, 2))},
                      {"weight": SimpleNamespace(shape=(2, 3)), "unknown": object()}):
            with self.assertRaises(ValueError):
                render.validate_parameter_shapes(params, state, {"buffer"})

    def test_download_filter_only_selected_components(self):
        download = load_module("download_models")
        prepare = load_module("prepare")
        siblings = [SimpleNamespace(rfilename=name) for name in
                    ("transformer/model.safetensors", "vae/config.json", "scheduler/scheduler_config.json",
                     "text_encoder/model.safetensors", "tokenizer/tokenizer.json", "README.md")]
        selected = download.selected_files(siblings, prepare.load_pins()["models"]["hunyuan"])
        self.assertEqual([item.rfilename for item in selected],
                         ["transformer/model.safetensors", "vae/config.json", "scheduler/scheduler_config.json"])

    def test_bootstrap_help_has_no_environment_side_effects(self):
        with tempfile.TemporaryDirectory() as directory:
            import os
            env = dict(os.environ, HOME=directory)
            result = subprocess.run(["bash", str(HERE / "bootstrap.sh"), "--help"],
                                    capture_output=True, text=True, env=env)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("JOB", result.stdout)
            self.assertEqual(list(Path(directory).iterdir()), [])

    def test_download_hash_validation_catches_corruption(self):
        download = load_module("download_models")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "data"
            path.write_bytes(b"original")
            digest = hashlib.sha256(b"original").hexdigest()
            download.verify_file(path, 8, digest)
            path.write_bytes(b"tampered")
            with self.assertRaisesRegex(ValueError, "hash"):
                download.verify_file(path, 8, digest)

    def test_bootstrap_pip_check_allows_only_known_decord_tag_mismatch(self):
        # Real Thunder output: decord's wheel says cp36-cp36m inside, so pip check exits 1 on Python 3.11.
        decord = "decord 0.6.0 is not supported on this platform"
        cases = (("No broken requirements found.", 0, True), (decord, 1, True),
                 (decord + "\ntorch 2.4.1 has requirement sympy, which is not installed.", 1, False),
                 ("torch 2.4.1 has requirement sympy, which is not installed.", 1, False), ("", 1, False))
        with tempfile.TemporaryDirectory() as directory:
            python = Path(directory) / "python"
            python.write_text('#!/usr/bin/env bash\ntest "$1 $2 $3" = "-m pip check"\n'
                              'printf "%s" "$STUB_OUTPUT"\nexit "$STUB_CODE"\n')
            python.chmod(0o755)
            import os
            for output, code, allowed in cases:
                env = dict(os.environ, STUB_OUTPUT=output, STUB_CODE=str(code))
                result = subprocess.run(["bash", "-euc", 'source "$1"; rea_pip_check "$2"', "test",
                                         str(HERE / "bootstrap.sh"), str(python)],
                                        capture_output=True, text=True, env=env)
                self.assertEqual(result.returncode == 0, allowed, (output, result.stderr))

    @unittest.skipUnless(shutil.which("git"), "Git required")
    def test_bootstrap_fresh_local_clone_reaches_checkout_and_next_gate(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            repository, checkout = root / "origin", root / "upstream"
            subprocess.run(["git", "init", "-q", str(repository)], check=True)
            (repository / "code.py").write_text("print('pinned code')\n")
            subprocess.run(["git", "-C", str(repository), "add", "code.py"], check=True)
            subprocess.run(["git", "-C", str(repository), "-c", "user.name=Test", "-c",
                            "user.email=test@example.invalid", "commit", "-qm", "fixture"], check=True)
            revision = subprocess.check_output(["git", "-C", str(repository), "rev-parse", "HEAD"], text=True).strip()
            gate = root / "next-gate"
            script = ('source "$1"; rea_checkout_upstream "$2" "$3" "$4"; '
                      'test "$(git -C "$4" rev-parse HEAD)" = "$3"; '
                      'test -f "$4/code.py"; printf reached > "$5"')
            result = subprocess.run(["bash", "-euc", script, "test", str(HERE / "bootstrap.sh"),
                                     str(repository), revision, str(checkout), str(gate)],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(gate.read_text(), "reached")
            (checkout / "code.py").write_text("unreviewed change\n")
            result = subprocess.run(["bash", "-euc", script, "test", str(HERE / "bootstrap.sh"),
                                     str(repository), revision, str(checkout), str(gate)],
                                    capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("modified upstream", result.stderr)


    def test_crop_mode_sends_only_the_face_crop_and_drops_two_reference_wording(self):
        render = load_module("render")
        prepare = load_module("prepare")
        text = prepare.DEFAULT_PROMPT.read_text()
        both, crop = prepare.make_prompt(text, "her"), prepare.make_prompt(text, "her", "crop")
        self.assertIn("small black handbag", crop)
        self.assertIn("Copy the person's motion in this source shot exactly", crop)
        for phrase in ("first reference", "second reference", "full-body"):
            self.assertIn(phrase, both)
            self.assertNotIn(phrase, crop)
        with self.assertRaises(ValueError):
            prepare.make_prompt(text, "her", "original")
        shot = {"reference": "s02_her/her_reference.jpg",
                "reference_crop": {"path": "s02_her/her_head_shoulders.png"}}
        self.assertEqual(render.reference_paths({}, shot), ["s02_her/her_reference.jpg", "s02_her/her_head_shoulders.png"])
        self.assertEqual(render.reference_paths({"reference_mode": "crop"}, shot), ["s02_her/her_head_shoulders.png"])


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg required")
class FFmpegIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.prepare = load_module("prepare")
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.media = self.root / "media"
        self.media.mkdir()
        for who in ("him", "her"):
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                            "testsrc=size=64x48:rate=1", "-frames:v", "1", "-q:v", "2",
                            str(self.media / f"{who}_reference.jpg")], check=True)
        self.crop_file = self.root / "crops.json"
        self.crop_file.write_text(json.dumps({"schema_version": 1,
                                             "boxes": {"him": [8, 4, 40, 36], "her": [8, 4, 40, 36]}}))
        self.source = self.root / "source.mp4"
        self.make_source(self.source, 24)

    def tearDown(self):
        self.temp.cleanup()

    def make_source(self, path, fps):
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                        f"testsrc2=size=64x48:rate={fps}", "-frames:v", "76",
                        "-c:v", "libx264", "-qp", "0", str(path)], check=True)

    def run_prepare(self, output, source=None):
        return self.prepare.prepare_job(output, source or self.source, self.media,
                                        self.prepare.DEFAULT_SHOTS, self.prepare.DEFAULT_PROMPT,
                                        crop_file=self.crop_file)

    def hashes(self, path):
        result = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path),
                                 "-f", "framemd5", "-"], check=True, capture_output=True, text=True)
        return [line.rsplit(",", 1)[-1].strip() for line in result.stdout.splitlines()
                if line and not line.startswith("#")]

    def test_crops_preserve_decoded_pixels_and_record_source_provenance(self):
        job = self.root / "job"
        manifest = self.run_prepare(job)
        self.assertEqual(manifest["schema_version"], 2)
        self.assertEqual(manifest["render_order"], ["s02_her", "s01_him"])
        self.assertEqual([s["name"] for s in manifest["shots"]], ["s01_him", "s02_her"])
        for shot in manifest["shots"]:
            crop = shot["reference_crop"]
            self.assertEqual(crop["box_xyxy"], [8, 4, 40, 36])
            self.assertEqual(crop["source_dimensions"], [64, 48])
            self.assertEqual(crop["output_dimensions"], [32, 32])
            self.assertEqual(crop["source_sha256"], shot["reference_sha256"])
            self.assertEqual(crop["sha256"], hashlib.sha256((job / crop["path"]).read_bytes()).hexdigest())
            expected = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(job / shot["reference"]),
                                                "-vf", "format=rgb24,crop=32:32:8:4:exact=1", "-frames:v", "1",
                                                "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"])
            actual = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(job / crop["path"]),
                                              "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"])
            self.assertEqual(actual, expected)
            self.assertIn("same person", shot["prompt"])
            self.assertIn("first reference", shot["prompt"])

    def test_crop_tampering_wrong_provenance_and_render_order_are_rejected(self):
        job = self.root / "job"
        manifest = self.run_prepare(job)
        path = job / "manifest.json"
        original = path.read_text()
        mutations = [lambda m: m["shots"][0]["reference_crop"].update(box_xyxy=[0, 0, 32, 32]),
                     lambda m: m["shots"][0]["reference_crop"].update(source_sha256="0" * 64),
                     lambda m: m["shots"][0]["reference_crop"].update(path="s02_her/her_head_shoulders.png"),
                     lambda m: m.update(render_order=["s01_him", "s02_her"])]
        for mutate in mutations:
            changed = json.loads(original)
            mutate(changed)
            path.write_text(json.dumps(changed))
            with self.assertRaises(ValueError):
                self.prepare.validate_job(job)
        path.write_text(original)
        (job / manifest["shots"][0]["reference_crop"]["path"]).write_bytes(b"tampered")
        with self.assertRaisesRegex(ValueError, "hash"):
            self.prepare.validate_job(job)

    def test_crop_only_single_shot_job_validates_and_rejects_mode_tampering(self):
        job = self.root / "job"
        manifest = self.prepare.prepare_job(job, self.source, self.media, self.prepare.DEFAULT_SHOTS,
                                            self.prepare.DEFAULT_PROMPT, crop_file=self.crop_file,
                                            reference_mode="crop", render_order=["s02_her"])
        self.assertEqual(manifest["render_order"], ["s02_her"])
        self.assertEqual(manifest["reference_mode"], "crop")
        self.assertEqual(self.prepare.validate_job(job), manifest)
        for shot in manifest["shots"]:
            self.assertNotIn("first reference", shot["prompt"])
        path = job / "manifest.json"
        original = path.read_text()
        # Flipping the mode without re-freezing prompts, or an unknown mode/order, must not validate.
        for mutate in (lambda m: m.update(reference_mode="original+crop"),
                       lambda m: m.pop("reference_mode"),
                       lambda m: m.update(reference_mode="original"),
                       lambda m: m.update(render_order=["s02_her", "s02_her"]),
                       lambda m: m.update(render_order=[])):
            changed = json.loads(original)
            mutate(changed)
            path.write_text(json.dumps(changed))
            with self.assertRaises(ValueError):
                self.prepare.validate_job(job)
        path.write_text(original)
        with self.assertRaises(ValueError):
            self.prepare.prepare_job(self.root / "bad", self.source, self.media, self.prepare.DEFAULT_SHOTS,
                                     self.prepare.DEFAULT_PROMPT, crop_file=self.crop_file,
                                     render_order=["s01_him", "s02_her"])
        self.assertFalse((self.root / "bad").exists())

    def test_invalid_crop_boxes_fail_before_publishing_a_job(self):
        for index, box in enumerate(([-1, 4, 40, 36], [8, 4, 80, 36], [8, 4, 8, 36],
                                     [8, 4, 40, 49], [8, 4, 40.5, 36], [True, 4, 40, 36])):
            self.crop_file.write_text(json.dumps({"schema_version": 1,
                                                 "boxes": {"him": box, "her": [8, 4, 40, 36]}}))
            destination = self.root / f"invalid-{index}"
            with self.assertRaises(ValueError):
                self.run_prepare(destination)
            self.assertFalse(destination.exists())

    def test_portable_hash_manifest_real_frames_and_duplicate_tail(self):
        job = self.root / "job"
        manifest = self.run_prepare(job)
        self.assertEqual(manifest["fps"], 24)
        original = self.hashes(self.source)
        for shot in manifest["shots"]:
            clip = job / shot["video"]
            real = original[shot["first_frame"]:shot["last_frame"] + 1]
            self.assertEqual(self.hashes(clip), real + [real[-1]] * shot["tail_padding"])
            self.assertEqual((job / shot["reference"]).read_bytes(),
                             (self.media / f"{shot['who']}_reference.jpg").read_bytes())
            self.assertEqual(shot["video_sha256"], hashlib.sha256(clip.read_bytes()).hexdigest())
            self.assertFalse(Path(shot["video"]).is_absolute())
        moved = self.root / "relocated"
        shutil.move(job, moved)
        self.assertEqual(self.prepare.validate_job(moved), manifest)

    def test_reject_wrong_fps_missing_inputs_and_reuse(self):
        wrong = self.root / "wrong.mp4"
        self.make_source(wrong, 25)
        with self.assertRaisesRegex(ValueError, "24 fps"):
            self.run_prepare(self.root / "wrong-job", wrong)
        self.assertFalse((self.root / "wrong-job").exists())
        with self.assertRaises(FileNotFoundError):
            self.run_prepare(self.root / "missing-job", self.root / "absent.mp4")
        job = self.root / "job"
        self.run_prepare(job)
        with self.assertRaises(FileExistsError):
            self.run_prepare(job)

    def test_reject_hash_escape_casting_pins_and_stale_outputs(self):
        job = self.root / "job"
        manifest = self.run_prepare(job)
        manifest_path = job / "manifest.json"
        original = manifest_path.read_text()
        mutations = [lambda m: m["shots"][0].update(reference="../outside.jpg"),
                     lambda m: m["shots"][0].update(who="her"),
                     lambda m: m["pins"]["upstream"].update(revision="wrong")]
        for mutate in mutations:
            changed = json.loads(original)
            mutate(changed)
            manifest_path.write_text(json.dumps(changed))
            with self.assertRaises(ValueError):
                self.prepare.validate_job(job)
        manifest_path.write_text(original)
        (job / manifest["shots"][0]["reference"]).write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "hash"):
            self.prepare.validate_job(job)
        (job / manifest["shots"][0]["reference"]).write_bytes(
            (self.media / "him_reference.jpg").read_bytes())
        (job / "out").mkdir()
        (job / "out/stale.mp4").write_bytes(b"stale")
        with self.assertRaisesRegex(ValueError, "out"):
            self.prepare.validate_job(job)

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "NumPy needed for adapter export test")
    def test_fake_pipeline_exports_full_and_trimmed_counts_without_resize(self):
        import numpy as np
        render = load_module("render")
        job = self.root / "job"
        manifest = self.run_prepare(job)
        for shot in manifest["shots"]:
            shot["native_geometry"] = {"width": 64, "height": 48}
            seen = []
            generated = np.random.default_rng(42).random(
                (1, shot["model_frames"], 48, 64, 3), dtype=np.float32)

            def fake_pipeline(**kwargs):
                seen.append(kwargs)
                return SimpleNamespace(frames=generated)

            references = [object(), object()]
            render.render_shot(fake_pipeline, job, manifest, shot, references)
            folder = job / "out" / shot["name"]
            raw, final = self.prepare.probe_video(folder / "raw.mp4"), self.prepare.probe_video(folder / "video.mp4")
            self.assertEqual(raw["frames"], shot["model_frames"])
            self.assertEqual(final["frames"], shot["source_frames"])
            self.assertEqual((final["width"], final["height"]), (64, 48))
            expected = subprocess.run(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                                       "-s:v", "64x48", "-r", "24", "-i", "pipe:0", "-pix_fmt", "yuv420p",
                                       "-f", "framemd5", "-"],
                                      input=(generated[0] * 255).round().astype(np.uint8).tobytes(),
                                      check=True, capture_output=True).stdout.decode()
            expected_hashes = [line.rsplit(",", 1)[-1].strip() for line in expected.splitlines()
                               if line and not line.startswith("#")]
            self.assertEqual(self.hashes(folder / "raw.mp4"), expected_hashes)
            profile = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
                                               "-show_entries", "stream=profile", "-of", "csv=p=0",
                                               str(folder / "video.mp4")], text=True).strip()
            self.assertEqual(profile, "High")
            self.assertEqual(seen[0]["ref_images"], [references])
            self.assertTrue((folder / "metadata.json").is_file())
            with self.assertRaises(FileExistsError):
                render.render_shot(fake_pipeline, job, manifest, shot, object())

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "NumPy needed for adapter export test")
    def test_adapter_rejects_unexpected_frame_count_and_geometry(self):
        import numpy as np
        render = load_module("render")
        job = self.root / "job"
        manifest = self.run_prepare(job)
        shot = manifest["shots"][0]
        shot["native_geometry"] = {"width": 64, "height": 48}
        for shape in ((1, 47, 48, 64, 3), (1, 49, 32, 64, 3)):
            with self.assertRaises(ValueError):
                render.render_shot(lambda **kw: SimpleNamespace(frames=np.zeros(shape, dtype=np.float32)),
                                   job, manifest, shot, object())
        self.assertFalse((job / "out" / shot["name"]).exists())


if __name__ == "__main__":
    unittest.main()
