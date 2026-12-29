export interface SgTabItem {
  label: string;
  /** Names the panel slot. Defaults to the tab's index. */
  key?: string;
  /** Optional fixed id for the tab; the panel id is this plus "-panel". */
  id?: string;
  disabled?: boolean;
}
