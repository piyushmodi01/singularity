import type { InjectionKey, Ref } from "vue";

export interface ChoiceGroupContext {
  name: Ref<string>;
  model: Ref<unknown>;
}

export const choiceGroupKey: InjectionKey<ChoiceGroupContext> = Symbol("sg-choice-group");
