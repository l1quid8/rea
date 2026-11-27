// program: codex
// image base: 100000000
// pattern: 0x105e3c970
// matching symbols: 1

//=== __ZN10codex_core5tools9code_mode15CodeModeService28mark_cell_ready_for_dispatch17h41e765c804148102E 0x105e3c970 extent=1232 bytes ===

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void __ZN10codex_core5tools9code_mode15CodeModeService28mark_cell_ready_for_dispatch17h41e765c804148102E
               (long param_1,long param_2,long *param_3)

{
  byte bVar1;
  long *plVar2;
  code *pcVar3;
  long lVar4;
  int iVar5;
  uint uVar6;
  long *plVar7;
  long *plVar8;
  ulong uVar9;
  undefined8 extraout_x1;
  ulong uVar10;
  ulong uVar11;
  long *plVar12;
  undefined8 uVar13;
  long lVar14;
  long lVar15;
  long in_xzr;
  long lVar16;
  undefined1 auVar17 [16];
  long *plStack_a0;
  long *plStack_98;
  long lStack_90;
  long *plStack_88;
  ulong uStack_80;
  long *plStack_78;
  long *plStack_70;
  long *plStack_68;
  
  lVar15 = *(long *)(*(long *)(param_1 + 0x28) + 0x28);
  if (*(long *)(lVar15 + 0x10) == 0) {
    func_0x00010c00fe08(lVar15 + 0x10);
  }
  iVar5 = _pthread_mutex_lock();
  if (iVar5 != 0) {
    func_0x00010c259c84();
    goto code_r0x000105e3cd84;
  }
  if ((___RNvNtNtCsg55jX0GwzBC_3std9panicking11panic_count18GLOBAL_PANIC_COUNT & 0x7fffffffffffffff)
      == 0) {
    uVar6 = 0;
    plVar12 = *(long **)(param_2 + 0x10);
    if (plVar12 == (long *)0x0) goto LAB_105e3ca20;
code_r0x000105e3c9d4:
    uVar13 = *(undefined8 *)(param_2 + 8);
    plVar7 = (long *)_malloc(plVar12);
    if (plVar7 == (long *)0x0) {
      func_0x00010bdfeccc(1,plVar12);
      goto code_r0x000105e3cd84;
    }
    _memcpy(plVar7,uVar13,plVar12);
  }
  else {
    uVar6 = func_0x00010c259c2c();
    uVar6 = uVar6 ^ 1;
    plVar12 = *(long **)(param_2 + 0x10);
    if (plVar12 != (long *)0x0) goto code_r0x000105e3c9d4;
LAB_105e3ca20:
    plVar7 = (long *)0x1;
  }
  plStack_78 = plVar12;
  plStack_70 = plVar7;
  plStack_68 = plVar12;
  func_0x000105d53e70(&plStack_a0,lVar15 + 0x20,&plStack_78);
  lVar14 = lStack_90;
  plVar2 = plStack_98;
  plVar7 = plStack_a0;
  plVar12 = plStack_98;
  if (plStack_a0 != (long *)0x8000000000000000) {
    auVar17 = _malloc(0x158);
    plVar8 = auVar17._0_8_;
    if (plVar8 == (long *)0x0) {
      func_0x00010bdfecb4(8,0x158);
      goto code_r0x000105e3cd84;
    }
    plVar8[1] = 1;
    *plVar8 = 1;
    plVar8[3] = 0;
    plVar8[2] = 0;
    plVar8[5] = 0;
    plVar8[4] = 0;
    plVar8[7] = 0;
    plVar8[6] = 0;
    plVar8[9] = 0;
    plVar8[8] = 0;
    plVar8[0xb] = 0;
    plVar8[10] = 0;
    plVar8[0xd] = 0;
    plVar8[0xc] = 0;
    plVar8[0xf] = 0;
    plVar8[0xe] = 0;
    plVar8[0x11] = 0;
    plVar8[0x10] = 0;
    plVar8[0x13] = 0;
    plVar8[0x12] = 0;
    plVar8[0x15] = 0;
    plVar8[0x14] = 0;
    plVar8[0x17] = 0;
    plVar8[0x16] = 0;
    plVar8[0x19] = 0;
    plVar8[0x18] = 0;
    plVar8[0x1b] = 0;
    plVar8[0x1a] = 0;
    plVar8[0x1d] = 0;
    plVar8[0x1c] = 0;
    plVar8[0x1f] = 0;
    plVar8[0x1e] = 0;
    plVar8[0x21] = 0;
    plVar8[0x20] = 0;
    plVar8[0x23] = 0;
    plVar8[0x22] = 0;
    plVar8[0x25] = 0;
    plVar8[0x24] = 0;
    *(undefined8 *)((long)plVar8 + 0x131) = 0;
    *(undefined8 *)((long)plVar8 + 0x129) = 0;
    lVar4 = _UNK_10c388ae0;
    plVar8[0x29] = _UNK_10c388ae8;
    plVar8[0x28] = lVar4;
    plVar8[0x2a] = 1;
    lVar4 = *plVar8;
    *plVar8 = lVar4 + 1;
    if (lVar4 < 0) goto code_r0x000105e3cd84;
    plStack_68 = (long *)0x0;
    lVar4 = plVar8[0x29];
    plVar8[0x29] = lVar4 + -1;
    plStack_78 = plVar8;
    plStack_70 = plVar8;
    if (lVar4 == 1) {
      plVar12 = plVar8 + 0x23;
      if ((char)*plVar12 == '\0') {
        *(char *)plVar12 = '\x01';
      }
      else {
        func_0x00010c1fa0d8(plVar8 + 0x23,auVar17._8_8_,1000000000);
      }
      plStack_a0 = plVar8 + 0x22;
      lStack_90 = *plStack_a0;
      plStack_98 = plVar12;
      func_0x00010b82867c(&plStack_a0);
    }
    lVar4 = *plStack_70;
    *plStack_70 = lVar4 + -1;
    LORelease();
    if (lVar4 == 1) {
      DataMemoryBarrier(2,1);
      func_0x00010b34cd74(&plStack_70);
    }
    plVar12 = (long *)*plStack_88;
    uVar9 = plStack_88[1];
    uVar10 = uVar9 & uStack_80;
    lVar4 = *(long *)((long)plVar12 + uVar10);
    uVar11 = CONCAT17(-(lVar4 < 0),
                      CONCAT16(-((char)((ulong)lVar4 >> 0x30) < '\0'),
                               CONCAT15(-((char)((ulong)lVar4 >> 0x28) < '\0'),
                                        CONCAT14(-((char)((ulong)lVar4 >> 0x20) < '\0'),
                                                 CONCAT13(-((char)((ulong)lVar4 >> 0x18) < '\0'),
                                                          CONCAT12(-((char)((ulong)lVar4 >> 0x10) <
                                                                    '\0'),CONCAT11(-((char)((ulong)
                                                  lVar4 >> 8) < '\0'),-((char)lVar4 < '\0'))))))));
    if (uVar11 == 0) {
      lVar4 = 8;
      do {
        uVar10 = uVar10 + lVar4 & uVar9;
        lVar16 = *(long *)((long)plVar12 + uVar10);
        uVar11 = CONCAT17(-(lVar16 < 0),
                          CONCAT16(-((char)((ulong)lVar16 >> 0x30) < '\0'),
                                   CONCAT15(-((char)((ulong)lVar16 >> 0x28) < '\0'),
                                            CONCAT14(-((char)((ulong)lVar16 >> 0x20) < '\0'),
                                                     CONCAT13(-((char)((ulong)lVar16 >> 0x18) < '\0'
                                                               ),CONCAT12(-((char)((ulong)lVar16 >>
                                                                                  0x10) < '\0'),
                                                                          CONCAT11(-((char)((ulong)
                                                  lVar16 >> 8) < '\0'),-((char)lVar16 < '\0'))))))))
        ;
        lVar4 = lVar4 + 8;
      } while (uVar11 == 0);
    }
    uVar11 = (uVar11 & 0xaaaaaaaaaaaaaaaa) >> 1 | (uVar11 & 0x5555555555555555) << 1;
    uVar11 = (uVar11 & 0xcccccccccccccccc) >> 2 | (uVar11 & 0x3333333333333333) << 2;
    uVar11 = (uVar11 & 0xf0f0f0f0f0f0f0f0) >> 4 | (uVar11 & 0xf0f0f0f0f0f0f0f) << 4;
    uVar11 = (uVar11 & 0xff00ff00ff00ff00) >> 8 | (uVar11 & 0xff00ff00ff00ff) << 8;
    uVar11 = (uVar11 & 0xffff0000ffff0000) >> 0x10 | (uVar11 & 0xffff0000ffff) << 0x10;
    uVar11 = uVar10 + ((ulong)LZCOUNT(uVar11 >> 0x20 | uVar11 << 0x20) >> 3) & uVar9;
    uVar10 = (ulong)*(char *)((long)plVar12 + uVar11);
    if (-1 < *(char *)((long)plVar12 + uVar11)) {
      lVar4 = *plVar12;
      uVar10 = CONCAT17(-(lVar4 < 0),
                        CONCAT16(-((char)((ulong)lVar4 >> 0x30) < '\0'),
                                 CONCAT15(-((char)((ulong)lVar4 >> 0x28) < '\0'),
                                          CONCAT14(-((char)((ulong)lVar4 >> 0x20) < '\0'),
                                                   CONCAT13(-((char)((ulong)lVar4 >> 0x18) < '\0'),
                                                            CONCAT12(-((char)((ulong)lVar4 >> 0x10)
                                                                      < '\0'),CONCAT11(-((char)((
                                                  ulong)lVar4 >> 8) < '\0'),-((char)lVar4 < '\0'))))
                                                  ))));
      uVar10 = (uVar10 & 0xaaaaaaaaaaaaaaaa) >> 1 | (uVar10 & 0x5555555555555555) << 1;
      uVar10 = (uVar10 & 0xcccccccccccccccc) >> 2 | (uVar10 & 0x3333333333333333) << 2;
      uVar10 = (uVar10 & 0xf0f0f0f0f0f0f0f0) >> 4 | (uVar10 & 0xf0f0f0f0f0f0f0f) << 4;
      uVar10 = (uVar10 & 0xff00ff00ff00ff00) >> 8 | (uVar10 & 0xff00ff00ff00ff) << 8;
      uVar10 = (uVar10 & 0xffff0000ffff0000) >> 0x10 | (uVar10 & 0xffff0000ffff) << 0x10;
      uVar11 = (ulong)LZCOUNT(uVar10 >> 0x20 | uVar10 << 0x20) >> 3;
      uVar10 = (ulong)*(byte *)((long)plVar12 + uVar11);
    }
    bVar1 = (byte)(uStack_80 >> 0x38);
    *(byte *)((long)plVar12 + uVar11) = bVar1 >> 1;
    *(byte *)((long)plVar12 + (uVar11 - 8 & uVar9) + 8) = bVar1 >> 1;
    plVar12 = plVar12 + uVar11 * -10;
    plVar12[-10] = (long)plVar7;
    plVar12[-9] = (long)plVar2;
    plVar12[-8] = lVar14;
    plVar12[-7] = -0x8000000000000000;
    plVar12[-1] = (long)plVar8;
    plStack_88[3] = plStack_88[3] + 1;
    plStack_88[2] = plStack_88[2] - (uVar10 & 1);
  }
  lVar14 = plVar12[-7];
  if (lVar14 != -0x8000000000000000) {
    if (0 < plVar12[-4]) {
      _free(plVar12[-3]);
    }
    if (lVar14 != 0) {
      _free(plVar12[-6]);
    }
  }
  lVar14 = *param_3;
  lVar16 = param_3[3];
  lVar4 = param_3[2];
  plVar12[-6] = param_3[1];
  plVar12[-7] = lVar14;
  plVar12[-4] = lVar16;
  plVar12[-5] = lVar4;
  lVar14 = param_3[4];
  plVar12[-2] = param_3[5];
  plVar12[-3] = lVar14;
  plVar12 = (long *)plVar12[-1];
  plVar12[0x2a] = plVar12[0x2a] + 1;
  lVar14 = *plVar12;
  *plVar12 = lVar14 + 1;
  if (-1 < lVar14) {
    plStack_a0 = plVar12;
    if ((((uVar6 & 1) == 0) &&
        ((___RNvNtNtCsg55jX0GwzBC_3std9panicking11panic_count18GLOBAL_PANIC_COUNT &
         0x7fffffffffffffff) != 0)) && (uVar9 = func_0x00010c259c2c(), (uVar9 & 1) == 0)) {
      *(undefined1 *)(lVar15 + 0x18) = 1;
    }
    _pthread_mutex_unlock(*(undefined8 *)(lVar15 + 0x10));
    plVar7 = plVar12 + 0x26;
    if (*plVar7 == 0) {
      *plVar7 = 8;
    }
    else {
      func_0x00010c1f7a38(plVar12 + 0x26,extraout_x1,1000000000);
    }
    *(undefined1 *)(plVar12 + 0x27) = 1;
    plVar12[0x28] = plVar12[0x28] + 2;
    LORelease();
    if (*plVar7 == 8) {
      *plVar7 = in_xzr;
    }
    else {
      func_0x00010c1f894c(plVar12 + 0x26,0);
    }
    func_0x00010b837dd4(plVar12 + 2);
    LOAcquire();
    lVar15 = plStack_a0[0x2a];
    plStack_a0[0x2a] = lVar15 + -1;
    LORelease();
    if (lVar15 == 1) {
      plStack_a0[0x28] = plStack_a0[0x28] | 1;
      LORelease();
      func_0x00010b837dd4(plStack_a0 + 2);
    }
    lVar15 = *plStack_a0;
    *plStack_a0 = lVar15 + -1;
    LORelease();
    if (lVar15 == 1) {
      DataMemoryBarrier(2,1);
      func_0x00010b34cd74(&plStack_a0);
    }
    return;
  }
code_r0x000105e3cd84:
                    /* WARNING: Does not return */
  pcVar3 = (code *)SoftwareBreakpoint(1,0x105e3cd88);
  (*pcVar3)();
}



// produced 1 decompilations
