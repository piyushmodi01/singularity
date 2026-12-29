import { createApp, ref, h, defineComponent } from "vue";
import {
  SgButton, SgTag, SgSegmented, SgTabs, SgChoice, SgChoiceGroup, SgField, SgSelect, SgTokenfield, SgDatepicker,
  SgModal, SgToaster, useToast, SgPagination, SgBreadcrumbs, SgCard, vSgTooltip,
} from "../src";

const App = defineComponent({
  directives: { SgTooltip: vSgTooltip },
  components: { SgButton, SgTag, SgSegmented, SgTabs, SgChoice, SgChoiceGroup, SgField, SgSelect, SgTokenfield, SgDatepicker, SgModal, SgToaster, SgPagination, SgBreadcrumbs, SgCard },
  setup() {
    const toast = useToast();
    return {
      view: ref("week"), tab: ref(0), name: ref(""), team: ref("design"), people: ref(["ada@example.com"]),
      date: ref<string | null>(null), open: ref(false), page: ref(4), agree: ref(false), sw: ref(false), plan: ref("pro"),
      pressed: ref(false),
      notify: () => toast.show({ kind: "success", title: "Saved", message: "Your changes are live." }),
      views: [{ label: "Day", value: "day" }, { label: "Week", value: "week" }, { label: "Month", value: "month" }],
      tabs: [{ label: "Foundations" }, { label: "Components" }, { label: "Patterns" }],
      teams: [{ value: "design", label: "Design" }, { value: "engineering", label: "Engineering" }, { value: "product", label: "Product" }],
      crumbs: [{ label: "Components", href: "#a" }, { label: "Fields", href: "#b" }, { label: "Select" }],
    };
  },
  template: `
  <main style="padding:24px;display:grid;gap:24px;max-width:48rem;margin:auto">
    <div style="display:flex;gap:12px;align-items:center;flex-wrap:wrap">
      <SgButton id="b-primary" variant="primary" @click="open = true">Edit profile</SgButton>
      <SgButton id="b-toast" @click="notify">Toast</SgButton>
      <SgButton id="b-tip" variant="ghost" v-sg-tooltip="'Copies the token name'">Copy token</SgButton>
      <SgTag color="blue">Design</SgTag>
      <SgTag selectable v-model:pressed="pressed" color="cyan">Filter</SgTag>
    </div>
    <SgBreadcrumbs :items="crumbs" />
    <SgSegmented id="seg" :items="views" v-model="view" aria-label="View" />
    <p id="seg-v">{{ view }}</p>
    <SgTabs id="tabs" :tabs="tabs" v-model="tab" label="Sections">
      <template #0>Tokens are the single source of truth.</template>
      <template #1>Components use tokens only.</template>
      <template #2>Patterns say when to use which.</template>
    </SgTabs>
    <SgField id="fname" label="Work email" helper="We only use this for the invite." v-model="name" />
    <p id="name-v">{{ name }}</p>
    <SgSelect id="team" label="Team" :options="teams" v-model="team" />
    <p id="team-v">{{ team }}</p>
    <SgTokenfield id="people" label="Reviewers" help="Press Enter or comma to add." v-model="people" />
    <p id="people-v">{{ people.join('|') }}</p>
    <SgDatepicker id="date" label="Start date" help="Type 11/3/2026 or pick a day." v-model="date" />
    <p id="date-v">{{ date }}</p>
    <SgChoice type="check" v-model="agree">Email me about releases</SgChoice>
    <SgChoice type="switch" v-model="sw">Notifications</SgChoice>
    <SgChoiceGroup legend="Plan" name="plan" v-model="plan">
      <SgChoice type="radio" value="free">Free</SgChoice><SgChoice type="radio" value="pro">Pro</SgChoice>
    </SgChoiceGroup>
    <p id="choice-v">{{ agree }}|{{ sw }}|{{ plan }}</p>
    <SgPagination id="pager" :total="20" v-model:page="page" />
    <p id="page-v">{{ page }}</p>
    <SgCard><template #title>Tokens</template><template #body>Colour, type and space.</template></SgCard>
    <SgModal v-model="open" title="Edit profile" description="Changes are visible to your team.">
      <SgField id="mname" label="Display name" v-model="name" />
      <template #footer="{ close }"><SgButton variant="ghost" @click="close">Cancel</SgButton><SgButton variant="primary" @click="close">Save changes</SgButton></template>
    </SgModal>
    <SgToaster />
  </main>`,
});
createApp(App).mount("#app");
