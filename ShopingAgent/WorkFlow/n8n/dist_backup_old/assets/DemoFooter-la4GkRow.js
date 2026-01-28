import { C as computed, E as createCommentVNode, P as defineComponent, T as createBlock, et as openBlock } from "./vue.runtime.esm-bundler-tP5dCd7J.js";
import "./_MapCache-CTLYcrqL.js";
import "./src-B2oELGmo.js";
import "./en-b3uD8cvU.js";
import "./preload-helper-CR0ecmWK.js";
import "./_plugin-vue_export-helper-BwBpWJRZ.js";
import "./truncate-BTyLZTym.js";
import "./icon-C9SA8uzV.js";
import "./overlay-k9r2T_33.js";
import "./empty-C2SrrehM.js";
import "./useMessage-CirowfL_.js";
import { o as useWorkflowsStore } from "./useTelemetry-XzucdD24.js";
import "./useToast-CB8KCF9J.js";
import "./sanitize-html-B9msDoKc.js";
import "./CalendarDate-DxkU3CHY.js";
import "./path-browserify-BnEsEkpq.js";
import "./constants-D6JiKKkT.js";
import "./merge-C1Hju3hS.js";
import "./assistant.store-B2cmMDmC.js";
import "./_baseOrderBy-CmmvHYFP.js";
import "./dateformat-CMLc6OKJ.js";
import "./useDebounce-NtmhYyVh.js";
import "./useExternalHooks-CanlZaMJ.js";
import "./useStyles-DhM0cpS7.js";
import "./chatPanel.store-DR6_2fO1.js";
import "./npsSurvey.store-DdAllOe0.js";
import "./cloudPlan.store-BYso6C88.js";
import "./templates.store-XVlid53K.js";
import "./focusPanel.store-CAq_D2o1.js";
import "./useWorkflowSaving-CvbN6kYA.js";
import "./retry-CalJieID.js";
import "./executions.store-CRBO4CkO.js";
import "./useRunWorkflow-C2pyZtfI.js";
import "./usePinnedData-DNvxJk23.js";
import "./nodeCreator.store-CqmEHUCV.js";
import "./nodeIcon-Cp--7sue.js";
import "./useClipboard-COtnERj0.js";
import "./useCanvasOperations-qhIsCz16.js";
import { t as LogsPanel_default } from "./LogsPanel-C1xn0Tle.js";
import "./folders.store-CyJOi9gi.js";
import "./NodeIcon-D7KIHcgo.js";
import "./KeyboardShortcutTooltip-C5btazOw.js";
import "./isEmpty-D2rND_x4.js";
import "./NDVEmptyState-D8cI_Pxc.js";
import "./externalSecrets.ee.store-DU7EBFAb.js";
import "./uniqBy-CVF0Q0L_.js";
import "./RunDataHtml-CWUzYFMz.js";
import "./VueMarkdown-DCjylrvf.js";
import "./schemaPreview.store-Cts3RZ9Q.js";
import "./FileSaver.min-BZ3jw69B.js";
import "./vue-json-pretty-DsYkKELy.js";
import "./dateFormatter-C99tCtnT.js";
import "./useExecutionHelpers-Dfz-YVHY.js";
import "./fileUtils-BIVczUdz.js";
import "./useKeybindings-ehtm61n_.js";
import "./core-DntzLlqD.js";
import "./ChatFile-CMXjuFjq.js";
import "./xml-DSIt30t0.js";
import "./AnimatedSpinner-g6zev3_N.js";
import "./useLogsTreeExpand-DU1MroSg.js";
import "./core-CHHLv5cF.js";
var DemoFooter_default = /* @__PURE__ */ defineComponent({
	__name: "DemoFooter",
	setup(__props) {
		const workflowsStore = useWorkflowsStore();
		const hasExecutionData = computed(() => workflowsStore.workflowExecutionData);
		return (_ctx, _cache) => {
			return hasExecutionData.value ? (openBlock(), createBlock(LogsPanel_default, {
				key: 0,
				"is-read-only": true
			})) : createCommentVNode("", true);
		};
	}
});
export { DemoFooter_default as default };
