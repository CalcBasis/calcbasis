import { WorkerEntrypoint } from "cloudflare:workers";

export default class extends WorkerEntrypoint {
	async call(method, paramsJson) {
		const params = JSON.parse(paramsJson);
		if (method === "ping") return JSON.stringify({ status: "ok", engine: "mock", engine_version: "mock" });
		return JSON.stringify({ status: "ok", mock: true, method, params });
	}
	async fetch() {
		return new Response("mock engine");
	}
}
