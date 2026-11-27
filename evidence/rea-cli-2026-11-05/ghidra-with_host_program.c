// program: codex
// image base: 100000000
// pattern: 0x1058f74b8-0x1058f759c
// matching symbols: 1

//=== __ZN10codex_core14code_mode_host39ProcessOwnedGrpcCodeModeSessionProvider17with_host_program17hd9ff4519ea118084E 0x1058f74b8 extent=228 bytes ===

void __ZN10codex_core14code_mode_host39ProcessOwnedGrpcCodeModeSessionProvider17with_host_program17hd9ff4519ea118084E
               (undefined8 *param_1,undefined8 *param_2)

{
  code *pcVar1;
  undefined8 *puVar2;
  undefined8 uVar3;
  undefined8 uStack_a8;
  undefined8 uStack_a0;
  uint7 uStack_77;
  undefined8 uStack_68;
  undefined8 uStack_60;
  undefined8 uStack_58;
  undefined8 uStack_50;
  undefined8 uStack_48;
  undefined8 uStack_40;
  
  puVar2 = (undefined8 *)_malloc(0x58);
  if (puVar2 != (undefined8 *)0x0) {
    puVar2[5] = uStack_68;
    puVar2[4] = 4;
    puVar2[7] = uStack_58;
    puVar2[6] = uStack_60;
    puVar2[9] = uStack_48;
    puVar2[8] = uStack_50;
    puVar2[10] = uStack_40;
    puVar2[1] = 1;
    *puVar2 = 1;
    puVar2[3] = (ulong)uStack_77 << 8;
    puVar2[2] = 0;
    uVar3 = *param_2;
    param_1[1] = param_2[1];
    *param_1 = uVar3;
    uVar3 = param_2[2];
    param_1[5] = uStack_a0;
    param_1[4] = uStack_a8;
    param_1[6] = 3;
    param_1[2] = uVar3;
    param_1[3] = puVar2;
    return;
  }
  func_0x00010bdfecb4(8,0x58);
                    /* WARNING: Does not return */
  pcVar1 = (code *)SoftwareBreakpoint(1,0x1058f756c);
  (*pcVar1)();
}



// produced 1 decompilations
