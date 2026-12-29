import { defineComponent, h, type PropType } from "vue";
import { icons, type IconName } from "./icons";

export const SgIcon = defineComponent({
  name: "SgIcon",
  props: { name: { type: String as PropType<IconName>, required: true } },
  setup(props) {
    return () =>
      h("svg", {
        class: "sg-icon",
        viewBox: "0 0 16 16",
        fill: "none",
        "aria-hidden": "true",
        innerHTML: icons[props.name],
      });
  },
});
