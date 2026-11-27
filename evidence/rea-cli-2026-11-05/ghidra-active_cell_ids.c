// program: codex
// image base: 100000000
// pattern: 0x105e42db0
// matching symbols: 1

//=== __ZN10codex_core5tools9code_mode8delegate22CodeModeDispatchBroker15active_cell_ids17hb9e8de599c59fd2dE 0x105e42db0 extent=256 bytes ===

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void __ZN10codex_core5tools9code_mode8delegate22CodeModeDispatchBroker15active_cell_ids17hb9e8de599c59fd2dE
               (undefined8 param_1,long param_2)

{
  int iVar1;
  uint uVar2;
  ulong uVar3;
  long lVar4;
  ulong *unaff_x22;
  long lVar5;
  long *plStack_58;
  ulong uStack_50;
  long *plStack_48;
  long lStack_40;
  undefined8 uStack_38;
  
  lVar4 = *(long *)(param_2 + 0x18);
  if (*(long *)(lVar4 + 0x10) == 0) {
    func_0x00010c00fe08(lVar4 + 0x10);
    iVar1 = _pthread_mutex_lock();
    if (iVar1 != 0) goto LAB_105e42e70;
code_r0x000105e42ddc:
    unaff_x22 = (ulong *)&__RNvNtNtCsg55jX0GwzBC_3std9panicking11panic_count18GLOBAL_PANIC_COUNT;
    if ((___RNvNtNtCsg55jX0GwzBC_3std9panicking11panic_count18GLOBAL_PANIC_COUNT &
        0x7fffffffffffffff) == 0) {
      uVar2 = 0;
      goto code_r0x000105e42df4;
    }
  }
  else {
    iVar1 = _pthread_mutex_lock();
    if (iVar1 == 0) goto code_r0x000105e42ddc;
LAB_105e42e70:
    func_0x00010c259c84();
  }
  uVar2 = func_0x00010c259c2c();
  uVar2 = uVar2 ^ 1;
code_r0x000105e42df4:
  plStack_58 = *(long **)(lVar4 + 0x20);
  lStack_40 = (long)plStack_58 + *(long *)(lVar4 + 0x28) + 1;
  plStack_48 = plStack_58 + 1;
  lVar5 = *plStack_58;
  uStack_50 = CONCAT17(-(-1 < lVar5),
                       CONCAT16(-(-1 < (char)((ulong)lVar5 >> 0x30)),
                                CONCAT15(-(-1 < (char)((ulong)lVar5 >> 0x28)),
                                         CONCAT14(-(-1 < (char)((ulong)lVar5 >> 0x20)),
                                                  CONCAT13(-(-1 < (char)((ulong)lVar5 >> 0x18)),
                                                           CONCAT12(-(-1 < (char)((ulong)lVar5 >>
                                                                                 0x10)),
                                                                    CONCAT11(-(-1 < (char)((ulong)
                                                  lVar5 >> 8)),-(-1 < (char)lVar5)))))))) &
              0x8080808080808080;
  uStack_38 = *(undefined8 *)(lVar4 + 0x38);
  func_0x000104ed1df0(param_1,&plStack_58);
  if ((((uVar2 & 1) == 0) && ((*unaff_x22 & 0x7fffffffffffffff) != 0)) &&
     (uVar3 = func_0x00010c259c2c(), (uVar3 & 1) == 0)) {
    *(undefined1 *)(lVar4 + 0x18) = 1;
  }
  _pthread_mutex_unlock(*(undefined8 *)(lVar4 + 0x10));
  return;
}



// produced 1 decompilations
