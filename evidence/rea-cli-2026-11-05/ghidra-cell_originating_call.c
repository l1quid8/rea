// program: codex
// image base: 100000000
// pattern: 0x105e3c6b4
// matching symbols: 1

//=== __ZN10codex_core5tools9code_mode15CodeModeService21cell_originating_call17ha5f31b9109f7a0f8E 0x105e3c6b4 extent=700 bytes ===

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void __ZN10codex_core5tools9code_mode15CodeModeService21cell_originating_call17ha5f31b9109f7a0f8E
               (long *param_1,long param_2,long param_3)

{
  long lVar1;
  ulong uVar2;
  ulong uVar3;
  code *pcVar4;
  int iVar5;
  uint uVar6;
  ulong uVar7;
  long lVar8;
  ulong uVar9;
  byte bVar10;
  long lVar11;
  long lVar12;
  ulong *unaff_x24;
  long lVar13;
  long lVar14;
  byte bVar15;
  undefined8 uVar16;
  
  lVar14 = *(long *)(*(long *)(param_2 + 0x28) + 0x28);
  if (*(long *)(lVar14 + 0x10) == 0) {
    func_0x00010c00fe08(lVar14 + 0x10);
    iVar5 = _pthread_mutex_lock();
    if (iVar5 == 0) goto code_r0x000105e3c6f8;
LAB_105e3c8b0:
    func_0x00010c259c84();
  }
  else {
    iVar5 = _pthread_mutex_lock();
    if (iVar5 != 0) goto LAB_105e3c8b0;
code_r0x000105e3c6f8:
    unaff_x24 = (ulong *)&__RNvNtNtCsg55jX0GwzBC_3std9panicking11panic_count18GLOBAL_PANIC_COUNT;
    if ((___RNvNtNtCsg55jX0GwzBC_3std9panicking11panic_count18GLOBAL_PANIC_COUNT &
        0x7fffffffffffffff) == 0) {
      uVar6 = 0;
      lVar11 = *(long *)(lVar14 + 0x38);
      goto joined_r0x000105e3c8c4;
    }
  }
  uVar6 = func_0x00010c259c2c();
  uVar6 = uVar6 ^ 1;
  lVar11 = *(long *)(lVar14 + 0x38);
joined_r0x000105e3c8c4:
  if (lVar11 != 0) {
    uVar7 = func_0x0001061b66c4(lVar14 + 0x40,param_3);
    lVar11 = 0;
    lVar12 = *(long *)(lVar14 + 0x20);
    uVar2 = *(ulong *)(lVar14 + 0x28);
    bVar10 = (byte)(uVar7 >> 0x39);
    lVar8 = *(long *)(param_3 + 8);
    lVar13 = *(long *)(param_3 + 0x10);
    uVar7 = uVar7 & uVar2;
    uVar16 = *(undefined8 *)(lVar12 + uVar7);
    uVar9 = CONCAT17(-((byte)((ulong)uVar16 >> 0x38) == bVar10),
                     CONCAT16(-((byte)((ulong)uVar16 >> 0x30) == bVar10),
                              CONCAT15(-((byte)((ulong)uVar16 >> 0x28) == bVar10),
                                       CONCAT14(-((byte)((ulong)uVar16 >> 0x20) == bVar10),
                                                CONCAT13(-((byte)((ulong)uVar16 >> 0x18) == bVar10),
                                                         CONCAT12(-((byte)((ulong)uVar16 >> 0x10) ==
                                                                   bVar10),CONCAT11(-((byte)((ulong)
                                                  uVar16 >> 8) == bVar10),-((byte)uVar16 == bVar10))
                                                  )))))) & 0x8080808080808080;
    do {
      for (; uVar9 != 0; uVar9 = uVar9 - 1 & uVar9) {
        uVar3 = (uVar9 >> 7 & 0xff00ff00ff00ff00) >> 8 | (uVar9 >> 7 & 0xff00ff00ff00ff) << 8;
        uVar3 = (uVar3 & 0xffff0000ffff0000) >> 0x10 | (uVar3 & 0xffff0000ffff) << 0x10;
        lVar1 = lVar12 + (uVar7 + ((ulong)LZCOUNT(uVar3 >> 0x20 | uVar3 << 0x20) >> 3) & uVar2) *
                         -0x50;
        if ((lVar13 == *(long *)(lVar1 + -0x40)) &&
           (iVar5 = _memcmp(lVar8,*(undefined8 *)(lVar1 + -0x48),lVar13), iVar5 == 0)) {
          lVar11 = -0x8000000000000000;
          if (*(long *)(lVar1 + -0x38) == -0x8000000000000000) {
            *param_1 = -0x8000000000000000;
            unaff_x24 = (ulong *)&
                                 __RNvNtNtCsg55jX0GwzBC_3std9panicking11panic_count18GLOBAL_PANIC_COUNT
            ;
          }
          else {
            if (*(long *)(lVar1 + -0x20) == -0x8000000000000000) {
              lVar12 = *(long *)(lVar1 + -0x28);
              if (lVar12 != 0) goto code_r0x000105e3c854;
code_r0x000105e3c884:
              lVar13 = 1;
            }
            else {
              lVar11 = *(long *)(lVar1 + -0x10);
              if (lVar11 == 0) {
                lVar8 = 1;
                lVar12 = *(long *)(lVar1 + -0x28);
              }
              else {
                uVar16 = *(undefined8 *)(lVar1 + -0x18);
                lVar8 = _malloc(lVar11);
                if (lVar8 == 0) {
                  func_0x00010bdfeccc(1,lVar11);
                  goto code_r0x000105e3c938;
                }
                _memcpy(lVar8,uVar16,lVar11);
                lVar12 = *(long *)(lVar1 + -0x28);
              }
              if (lVar12 == 0) goto code_r0x000105e3c884;
code_r0x000105e3c854:
              uVar16 = *(undefined8 *)(lVar1 + -0x30);
              lVar13 = _malloc(lVar12);
              if (lVar13 == 0) {
                func_0x00010bdfeccc(1,lVar12);
code_r0x000105e3c938:
                    /* WARNING: Does not return */
                pcVar4 = (code *)SoftwareBreakpoint(1,0x105e3c93c);
                (*pcVar4)();
              }
              _memcpy(lVar13,uVar16,lVar12);
            }
            *param_1 = lVar12;
            param_1[1] = lVar13;
            param_1[2] = lVar12;
            param_1[3] = lVar11;
            param_1[4] = lVar8;
            param_1[5] = lVar11;
            unaff_x24 = (ulong *)&
                                 __RNvNtNtCsg55jX0GwzBC_3std9panicking11panic_count18GLOBAL_PANIC_COUNT
            ;
          }
          goto code_r0x000105e3c8d0;
        }
        unaff_x24 = (ulong *)&__RNvNtNtCsg55jX0GwzBC_3std9panicking11panic_count18GLOBAL_PANIC_COUNT
        ;
      }
      bVar15 = NEON_umaxv(CONCAT17(-((char)((ulong)uVar16 >> 0x38) == -1),
                                   CONCAT16(-((char)((ulong)uVar16 >> 0x30) == -1),
                                            CONCAT15(-((char)((ulong)uVar16 >> 0x28) == -1),
                                                     CONCAT14(-((char)((ulong)uVar16 >> 0x20) == -1)
                                                              ,CONCAT13(-((char)((ulong)uVar16 >>
                                                                                0x18) == -1),
                                                                        CONCAT12(-((char)((ulong)
                                                  uVar16 >> 0x10) == -1),
                                                  CONCAT11(-((char)((ulong)uVar16 >> 8) == -1),
                                                           -((char)uVar16 == -1)))))))),1);
      if ((bVar15 & 1) != 0) break;
      lVar11 = lVar11 + 8;
      uVar7 = uVar7 + lVar11 & uVar2;
      uVar16 = *(undefined8 *)(lVar12 + uVar7);
      uVar9 = CONCAT17(-((byte)((ulong)uVar16 >> 0x38) == bVar10),
                       CONCAT16(-((byte)((ulong)uVar16 >> 0x30) == bVar10),
                                CONCAT15(-((byte)((ulong)uVar16 >> 0x28) == bVar10),
                                         CONCAT14(-((byte)((ulong)uVar16 >> 0x20) == bVar10),
                                                  CONCAT13(-((byte)((ulong)uVar16 >> 0x18) == bVar10
                                                            ),CONCAT12(-((byte)((ulong)uVar16 >>
                                                                               0x10) == bVar10),
                                                                       CONCAT11(-((byte)((ulong)
                                                  uVar16 >> 8) == bVar10),-((byte)uVar16 == bVar10))
                                                  )))))) & 0x8080808080808080;
    } while( true );
  }
  *param_1 = -0x8000000000000000;
code_r0x000105e3c8d0:
  if ((((uVar6 & 1) == 0) && ((*unaff_x24 & 0x7fffffffffffffff) != 0)) &&
     (uVar9 = func_0x00010c259c2c(), (uVar9 & 1) == 0)) {
    *(undefined1 *)(lVar14 + 0x18) = 1;
  }
                    /* WARNING: Could not recover jumptable at 0x00010c278560. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*(code *)PTR__pthread_mutex_unlock_10fa88b70)(*(undefined8 *)(lVar14 + 0x10));
  return;
}



// produced 1 decompilations
