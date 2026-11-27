// program: codex
// image base: 100000000
// pattern: 0x105e5ad1c-0x105e5af2c
// matching symbols: 1

//=== __ZN10codex_core5tools9spec_plan26is_excluded_from_code_mode17h17b0c3a04de7fe10E 0x105e5ad1c extent=528 bytes ===

/* WARNING: Removing unreachable block (ram,0x000105e5ad84) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined8
__ZN10codex_core5tools9spec_plan26is_excluded_from_code_mode17h17b0c3a04de7fe10E
          (long param_1,long param_2)

{
  code *pcVar1;
  int iVar2;
  long lVar3;
  undefined8 *puVar4;
  long lVar5;
  long lVar6;
  long lVar7;
  undefined8 uVar8;
  long lVar9;
  undefined8 *unaff_x24;
  long *plVar10;
  
  lVar7 = *(long *)(param_2 + 0x10);
  if (lVar7 == 0) {
    lVar3 = 1;
    if (*(long *)(param_2 + 0x18) == -0x8000000000000000) goto code_r0x000105e5ad74;
LAB_105e5ad9c:
    lVar9 = *(long *)(param_2 + 0x28);
    if (lVar9 != 0) {
      uVar8 = *(undefined8 *)(param_2 + 0x20);
      unaff_x24 = (undefined8 *)_malloc(lVar9);
      if (unaff_x24 == (undefined8 *)0x0) {
        func_0x00010bdfeccc(1,lVar9);
        goto code_r0x000105e5aefc;
      }
      _memcpy(unaff_x24,uVar8,lVar9);
      if (lVar9 == 0) goto LAB_105e5ae50;
      goto LAB_105e5adec;
    }
    unaff_x24 = (undefined8 *)0x1;
LAB_105e5ae50:
    puVar4 = (undefined8 *)_malloc(9);
    if (puVar4 != (undefined8 *)0x0) {
      *puVar4 = _UNK_10c75a14e;
      *(undefined1 *)(puVar4 + 1) = UNK_10c75a156;
      if (0 < lVar9) {
        _free(unaff_x24);
      }
      lVar9 = 9;
      lVar5 = *(long *)(param_1 + 0x468);
      lVar6 = *(long *)(lVar5 + 0x420);
      unaff_x24 = puVar4;
joined_r0x000105e5ae94:
      if (lVar6 == 0) {
        uVar8 = 0;
      }
      else {
        lVar6 = lVar6 * 0x18;
        plVar10 = (long *)(*(long *)(lVar5 + 0x418) + 0x10);
        do {
          if ((*plVar10 == lVar9) && (iVar2 = _memcmp(plVar10[-1],unaff_x24,lVar9), iVar2 == 0)) {
            uVar8 = 1;
            break;
          }
          plVar10 = plVar10 + 3;
          lVar6 = lVar6 + -0x18;
          uVar8 = 0;
        } while (lVar6 != 0);
      }
      if (lVar7 != 0) {
        _free(lVar3);
      }
      if (0 < lVar9) {
        _free(unaff_x24);
      }
      return uVar8;
    }
  }
  else {
    uVar8 = *(undefined8 *)(param_2 + 8);
    lVar3 = _malloc(lVar7);
    if (lVar3 != 0) {
      _memcpy(lVar3,uVar8,lVar7);
      if (*(long *)(param_2 + 0x18) != -0x8000000000000000) goto LAB_105e5ad9c;
code_r0x000105e5ad74:
      lVar9 = -0x8000000000000000;
LAB_105e5adec:
      if (lVar9 != -0x8000000000000000) {
        lVar5 = *(long *)(param_1 + 0x468);
        lVar6 = *(long *)(lVar5 + 0x420);
        goto joined_r0x000105e5ae94;
      }
      goto LAB_105e5ae50;
    }
    func_0x00010bdfeccc(1,lVar7);
  }
  func_0x00010bdfeccc(1,9);
code_r0x000105e5aefc:
                    /* WARNING: Does not return */
  pcVar1 = (code *)SoftwareBreakpoint(1,0x105e5af00);
  (*pcVar1)();
}



// produced 1 decompilations
