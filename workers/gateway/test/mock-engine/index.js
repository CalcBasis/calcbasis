import { WorkerEntrypoint } from "cloudflare:workers";

export default class extends WorkerEntrypoint {
	async call(method, paramsJson) {
		const params = JSON.parse(paramsJson);
		if (method === "ping") return JSON.stringify({ status: "ok", engine: "mock", engine_version: "mock" });
		if (method === "prepare_issue_report") {
			// Canned report in the shape calcbasis.issue_report.prepare returns.
			const fingerprint = params.result_hash ? "feedfacefeedface" : "0123456789abcdef";
			return JSON.stringify({
				status: "ok",
				repository: "calcbasis/calcbasis",
				title: `[mock] ${params.summary}`,
				body: `<!-- calcbasis-agent-report fingerprint:${fingerprint} -->\n\nmock body, channel ${params.channel}\n`,
				labels: ["agent-report", `category:${params.category}`],
				fingerprint,
				inputs_attached: false,
				submit_url: "https://github.com/calcbasis/calcbasis/issues/new?title=mock",
				submit_url_includes_body: true,
			});
		}
		return JSON.stringify({ status: "ok", mock: true, method, params });
	}
	async fetch() {
		return new Response("mock engine");
	}
}
