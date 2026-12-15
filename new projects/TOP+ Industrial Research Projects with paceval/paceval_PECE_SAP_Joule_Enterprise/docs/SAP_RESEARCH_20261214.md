# Current SAP research and scope notes (14 December 2026)

This review uses public SAP-authored material, not privileged SAP implementation access. It informs a **proposed** read-only research architecture; it does not prove that the user's tenant is provisioned for any particular Agent Gateway feature.

## Source-grounded observations

1. [Supplier Performance Assistant Agent with Joule Studio](https://developers.sap.com/tutorials/build-a-supplier-performance-assistant-agent/): SAP's current Joule tutorial covers supplier scorecards, operational KPIs, purchase order history and proposing approved alternate suppliers; it provides an apt domain context for shadow procurement screening.
2. [Supplier Disruption Response Agent](https://developers.sap.com/tutorials/build-a-supplier-disruption-response-agent-on-sap/): public Joule tutorial for disruption-driven procurement impact and human advice. It is not evidence that PECE was integrated.
3. [Joule Studio Agents](https://help.sap.com/docs/joule-studio/joule-studio/agents?version=CLOUD): describes tenant/system access prerequisites, BTP destinations, Agent Gateway and necessary authorizations.
4. [SAP architecture reference: Third-Party MCP Access](https://architecture.learning.sap.com/docs/ref-arch/137800): SAP MCP integration patterns are platform/tenant dependent. Prefer approved gateway or detached read-only BTP shadow export; never bypass access controls.
5. [Classic-edition external MCP instructions](https://help.sap.com/docs/Joule_Studio/45f9d2b8914b4f0ba731570ff9a85313/3d9dfad0bc39468292d508f0808a12fe.html): explicitly names Joule Studio classic edition, so no universal claim for every edition is justified.
6. [SAP BRFplus formula expressions](https://help.sap.com/docs/SAP_S4HANA_CLOUD/60a09f68f2444ceca31dcac2e7017945/1ec8c456e9824d89aac2707d65759ddd.html) and [BRFplus simulation](https://help.sap.com/docs/SAP_NETWEAVER_AS_ABAP_FOR_SOH_740/9d5c91746d2f48199bd465c3a4973b89/7d50a0345d004bfa9bc5168950a47a25.html?version=7.40.22): native SAP rule/formula calculation already exists. Evaluate rather than caricature this baseline.
7. [SAP Build Process Automation APIs](https://help.sap.com/docs/build-process-automation/sap-build-process-automation/using-sap-build-process-automation-apis?locale=en-US): native task/workflow interfaces must remain authoritative; PECE must not implement an unreviewed parallel approval path.
8. [Joule Studio best practices for custom agents](https://help.sap.com/docs/joule-studio-classic/joule-studio-classic-edition/best-practices-for-creating-joule-agents): tool-use and application trust boundaries need explicit implementation and operational review.

## Honest product boundary

The proposed PECE adapter is transport-neutral and **not registered to SAP Joule**. Its input contract accepts only an opaque context reference and a candidate integer quantity. All supplier/price/policy/evidence values are resolved from a trusted host fixture in the current study. A future SAP integration must prove trustworthy identities and system provenance, active policy governance, unit validity, source freshness and SAP workflow authority. The *current* study does none of the external system integration.

The experiment should compare, on matched eligible cases and common adjudicated ground truth, (A) standard agent and SAP-native workflow, (B) native SAP rules plus matched signed audit and repair features, and (C) PECE. Require independent replay and correct policy activation; do not make a unique-capability claim for textual formulas alone.
