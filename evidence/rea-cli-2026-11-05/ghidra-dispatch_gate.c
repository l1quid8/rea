// program: codex
// image base: 100000000
// pattern: 0x105e427c4
// matching symbols: 1

//=== __ZN10codex_core5tools9code_mode8delegate13dispatch_gate17h979fad0065806b27E 0x105e427c4 extent=884 bytes ===

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

long * __ZN10codex_core5tools9code_mode8delegate13dispatch_gate17h979fad0065806b27E
                 (long *param_1,long param_2)

{
  byte bVar1;
  long *plVar2;
  code *pcVar3;
  long lVar4;
  long lVar5;
  int iVar6;
  uint uVar7;
  long *plVar8;
  long *plVar9;
  ulong uVar10;
  ulong uVar11;
  ulong uVar12;
  long *plVar13;
  undefined8 uVar14;
  ulong *unaff_x28;
  long lVar15;
  undefined1 auVar16 [16];
  long *plStack_a0;
  long *plStack_98;
  long lStack_90;
  long *plStack_88;
  ulong uStack_80;
  long *plStack_78;
  long *plStack_70;
  long *plStack_68;
  
  if (*param_1 == 0) {
    func_0x00010c00fe08(param_1);
    iVar6 = _pthread_mutex_lock();
    if (iVar6 != 0) goto LAB_105e42854;
code_r0x000105e427fc:
    unaff_x28 = (ulong *)&__RNvNtNtCsg55jX0GwzBC_3std9panicking11panic_count18GLOBAL_PANIC_COUNT;
    if ((___RNvNtNtCsg55jX0GwzBC_3std9panicking11panic_count18GLOBAL_PANIC_COUNT &
        0x7fffffffffffffff) != 0) goto LAB_105e42858;
    uVar7 = 0;
    plVar13 = *(long **)(param_2 + 0x10);
    if (plVar13 != (long *)0x0) goto code_r0x000105e42820;
LAB_105e4286c:
    plVar8 = (long *)0x1;
  }
  else {
    iVar6 = _pthread_mutex_lock();
    if (iVar6 == 0) goto code_r0x000105e427fc;
LAB_105e42854:
    func_0x00010c259c84();
LAB_105e42858:
    uVar7 = func_0x00010c259c2c();
    uVar7 = uVar7 ^ 1;
    plVar13 = *(long **)(param_2 + 0x10);
    if (plVar13 == (long *)0x0) goto LAB_105e4286c;
code_r0x000105e42820:
    uVar14 = *(undefined8 *)(param_2 + 8);
    plVar8 = (long *)_malloc(plVar13);
    if (plVar8 == (long *)0x0) {
      func_0x00010bdfeccc(1,plVar13);
      goto code_r0x000105e42ad4;
    }
    _memcpy(plVar8,uVar14,plVar13);
  }
  plStack_78 = plVar13;
  plStack_70 = plVar8;
  plStack_68 = plVar13;
  func_0x000105d53e70(&plStack_a0,param_1 + 2,&plStack_78);
  lVar5 = lStack_90;
  plVar2 = plStack_98;
  plVar8 = plStack_a0;
  plVar13 = plStack_98;
  if (plStack_a0 != (long *)0x8000000000000000) {
    auVar16 = _malloc(0x158);
    plVar9 = auVar16._0_8_;
    if (plVar9 == (long *)0x0) {
      func_0x00010bdfecb4(8,0x158);
      goto code_r0x000105e42ad4;
    }
    plVar9[1] = 1;
    *plVar9 = 1;
    plVar9[3] = 0;
    plVar9[2] = 0;
    plVar9[5] = 0;
    plVar9[4] = 0;
    plVar9[7] = 0;
    plVar9[6] = 0;
    plVar9[9] = 0;
    plVar9[8] = 0;
    plVar9[0xb] = 0;
    plVar9[10] = 0;
    plVar9[0xd] = 0;
    plVar9[0xc] = 0;
    plVar9[0xf] = 0;
    plVar9[0xe] = 0;
    plVar9[0x11] = 0;
    plVar9[0x10] = 0;
    plVar9[0x13] = 0;
    plVar9[0x12] = 0;
    plVar9[0x15] = 0;
    plVar9[0x14] = 0;
    plVar9[0x17] = 0;
    plVar9[0x16] = 0;
    plVar9[0x19] = 0;
    plVar9[0x18] = 0;
    plVar9[0x1b] = 0;
    plVar9[0x1a] = 0;
    plVar9[0x1d] = 0;
    plVar9[0x1c] = 0;
    plVar9[0x1f] = 0;
    plVar9[0x1e] = 0;
    plVar9[0x21] = 0;
    plVar9[0x20] = 0;
    plVar9[0x23] = 0;
    plVar9[0x22] = 0;
    plVar9[0x25] = 0;
    plVar9[0x24] = 0;
    *(undefined8 *)((long)plVar9 + 0x131) = 0;
    *(undefined8 *)((long)plVar9 + 0x129) = 0;
    lVar4 = _UNK_10c388ae0;
    plVar9[0x29] = _UNK_10c388ae8;
    plVar9[0x28] = lVar4;
    plVar9[0x2a] = 1;
    lVar4 = *plVar9;
    *plVar9 = lVar4 + 1;
    if (lVar4 < 0) goto code_r0x000105e42ad4;
    plStack_68 = (long *)0x0;
    lVar4 = plVar9[0x29];
    plVar9[0x29] = lVar4 + -1;
    plStack_78 = plVar9;
    plStack_70 = plVar9;
    if (lVar4 == 1) {
      plVar13 = plVar9 + 0x23;
      if ((char)*plVar13 == '\0') {
        *(char *)plVar13 = '\x01';
      }
      else {
        func_0x00010c1fa0d8(plVar9 + 0x23,auVar16._8_8_,1000000000);
      }
      plStack_a0 = plVar9 + 0x22;
      lStack_90 = *plStack_a0;
      plStack_98 = plVar13;
      func_0x00010b82867c(&plStack_a0);
      unaff_x28 = (ulong *)&__RNvNtNtCsg55jX0GwzBC_3std9panicking11panic_count18GLOBAL_PANIC_COUNT;
    }
    lVar4 = *plStack_70;
    *plStack_70 = lVar4 + -1;
    LORelease();
    if (lVar4 == 1) {
      DataMemoryBarrier(2,1);
      func_0x00010b34cd74(&plStack_70);
    }
    plVar13 = (long *)*plStack_88;
    uVar10 = plStack_88[1];
    uVar11 = uVar10 & uStack_80;
    lVar4 = *(long *)((long)plVar13 + uVar11);
    uVar12 = CONCAT17(-(lVar4 < 0),
                      CONCAT16(-((char)((ulong)lVar4 >> 0x30) < '\0'),
                               CONCAT15(-((char)((ulong)lVar4 >> 0x28) < '\0'),
                                        CONCAT14(-((char)((ulong)lVar4 >> 0x20) < '\0'),
                                                 CONCAT13(-((char)((ulong)lVar4 >> 0x18) < '\0'),
                                                          CONCAT12(-((char)((ulong)lVar4 >> 0x10) <
                                                                    '\0'),CONCAT11(-((char)((ulong)
                                                  lVar4 >> 8) < '\0'),-((char)lVar4 < '\0'))))))));
    if (uVar12 == 0) {
      lVar4 = 8;
      do {
        uVar11 = uVar11 + lVar4 & uVar10;
        lVar15 = *(long *)((long)plVar13 + uVar11);
        uVar12 = CONCAT17(-(lVar15 < 0),
                          CONCAT16(-((char)((ulong)lVar15 >> 0x30) < '\0'),
                                   CONCAT15(-((char)((ulong)lVar15 >> 0x28) < '\0'),
                                            CONCAT14(-((char)((ulong)lVar15 >> 0x20) < '\0'),
                                                     CONCAT13(-((char)((ulong)lVar15 >> 0x18) < '\0'
                                                               ),CONCAT12(-((char)((ulong)lVar15 >>
                                                                                  0x10) < '\0'),
                                                                          CONCAT11(-((char)((ulong)
                                                  lVar15 >> 8) < '\0'),-((char)lVar15 < '\0'))))))))
        ;
        lVar4 = lVar4 + 8;
      } while (uVar12 == 0);
    }
    uVar12 = (uVar12 & 0xaaaaaaaaaaaaaaaa) >> 1 | (uVar12 & 0x5555555555555555) << 1;
    uVar12 = (uVar12 & 0xcccccccccccccccc) >> 2 | (uVar12 & 0x3333333333333333) << 2;
    uVar12 = (uVar12 & 0xf0f0f0f0f0f0f0f0) >> 4 | (uVar12 & 0xf0f0f0f0f0f0f0f) << 4;
    uVar12 = (uVar12 & 0xff00ff00ff00ff00) >> 8 | (uVar12 & 0xff00ff00ff00ff) << 8;
    uVar12 = (uVar12 & 0xffff0000ffff0000) >> 0x10 | (uVar12 & 0xffff0000ffff) << 0x10;
    uVar12 = uVar11 + ((ulong)LZCOUNT(uVar12 >> 0x20 | uVar12 << 0x20) >> 3) & uVar10;
    uVar11 = (ulong)*(char *)((long)plVar13 + uVar12);
    if (-1 < *(char *)((long)plVar13 + uVar12)) {
      lVar4 = *plVar13;
      uVar11 = CONCAT17(-(lVar4 < 0),
                        CONCAT16(-((char)((ulong)lVar4 >> 0x30) < '\0'),
                                 CONCAT15(-((char)((ulong)lVar4 >> 0x28) < '\0'),
                                          CONCAT14(-((char)((ulong)lVar4 >> 0x20) < '\0'),
                                                   CONCAT13(-((char)((ulong)lVar4 >> 0x18) < '\0'),
                                                            CONCAT12(-((char)((ulong)lVar4 >> 0x10)
                                                                      < '\0'),CONCAT11(-((char)((
                                                  ulong)lVar4 >> 8) < '\0'),-((char)lVar4 < '\0'))))
                                                  ))));
      uVar11 = (uVar11 & 0xaaaaaaaaaaaaaaaa) >> 1 | (uVar11 & 0x5555555555555555) << 1;
      uVar11 = (uVar11 & 0xcccccccccccccccc) >> 2 | (uVar11 & 0x3333333333333333) << 2;
      uVar11 = (uVar11 & 0xf0f0f0f0f0f0f0f0) >> 4 | (uVar11 & 0xf0f0f0f0f0f0f0f) << 4;
      uVar11 = (uVar11 & 0xff00ff00ff00ff00) >> 8 | (uVar11 & 0xff00ff00ff00ff) << 8;
      uVar11 = (uVar11 & 0xffff0000ffff0000) >> 0x10 | (uVar11 & 0xffff0000ffff) << 0x10;
      uVar12 = (ulong)LZCOUNT(uVar11 >> 0x20 | uVar11 << 0x20) >> 3;
      uVar11 = (ulong)*(byte *)((long)plVar13 + uVar12);
    }
    bVar1 = (byte)(uStack_80 >> 0x38);
    *(byte *)((long)plVar13 + uVar12) = bVar1 >> 1;
    *(byte *)((long)plVar13 + (uVar12 - 8 & uVar10) + 8) = bVar1 >> 1;
    plVar13 = plVar13 + uVar12 * -10;
    plVar13[-10] = (long)plVar8;
    plVar13[-9] = (long)plVar2;
    plVar13[-8] = lVar5;
    plVar13[-7] = -0x8000000000000000;
    plVar13[-1] = (long)plVar9;
    plStack_88[3] = plStack_88[3] + 1;
    plStack_88[2] = plStack_88[2] - (uVar11 & 1);
  }
  plVar13 = (long *)plVar13[-1];
  plVar13[0x2a] = plVar13[0x2a] + 1;
  lVar5 = *plVar13;
  *plVar13 = lVar5 + 1;
  if (-1 < lVar5) {
    if ((((uVar7 & 1) == 0) && ((*unaff_x28 & 0x7fffffffffffffff) != 0)) &&
       (uVar10 = func_0x00010c259c2c(), (uVar10 & 1) == 0)) {
      *(undefined1 *)(param_1 + 1) = 1;
    }
    _pthread_mutex_unlock(*param_1);
    return plVar13;
  }
code_r0x000105e42ad4:
                    /* WARNING: Does not return */
  pcVar3 = (code *)SoftwareBreakpoint(1,0x105e42ad8);
  (*pcVar3)();
}



// produced 1 decompilations
