/// <reference types="@cloudflare/workers-types" />
/// <reference path="../worker-configuration.d.ts" />

import { onRequestGet as getConfigs } from "../functions/api/configs/index";
import { onRequestGet as getConfigEvents } from "../functions/api/configs/[config]/events";
import { onRequestGet as getEvent } from "../functions/api/configs/[config]/events/[eventId]";
import { onRequestGet as getHealth } from "../functions/api/health";
import { onRequestGet as getManifest } from "../functions/api/manifest";

type ApiEnv = Env & { R2_BUCKET?: R2Bucket };

const jsonNotFound = () =>
  new Response(JSON.stringify({ error: "Not found" }), {
    status: 404,
    headers: { "Content-Type": "application/json" },
  });

export default {
  async fetch(request: Request, env: Env): Promise<Response> {
    const apiEnv: ApiEnv = env;
    const url = new URL(request.url);
    if (!url.pathname.startsWith("/api/")) {
      return env.ASSETS.fetch(request);
    }

    if (request.method !== "GET") {
      return new Response("Method not allowed", {
        status: 405,
        headers: { Allow: "GET" },
      });
    }

    if (url.pathname === "/api/health") return getHealth({ env: apiEnv });
    if (url.pathname === "/api/manifest") return getManifest({ env: apiEnv, request });
    if (url.pathname === "/api/configs") return getConfigs({ env: apiEnv });

    const eventMatch = url.pathname.match(
      /^\/api\/configs\/([^/]+)\/events\/([^/]+)$/,
    );
    if (eventMatch) {
      const [, config, eventId] = eventMatch;
      const response = await getEvent({ env: apiEnv, params: { config, eventId } });
      if (response.status !== 404) return response;

      const fixtureUrl = new URL(
        `/data/${config}/events/${eventId}.json`,
        request.url,
      );
      const fixture = await env.ASSETS.fetch(new Request(fixtureUrl, request));
      if (fixture.headers.get("Content-Type")?.includes("text/html")) {
        return response;
      }
      return fixture;
    }

    const eventsMatch = url.pathname.match(
      /^\/api\/configs\/([^/]+)\/events$/,
    );
    if (eventsMatch) {
      return getConfigEvents({
        env: apiEnv,
        params: { config: eventsMatch[1] },
        request,
      });
    }

    return jsonNotFound();
  },
};
