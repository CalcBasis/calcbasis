/**
 * Launch switch. While false, every page carries `noindex`. It is true now
 * that calcbasis.com is attached in cloudflare.config.ts.
 */
export const LAUNCHED = true;

export const CONTACT_EMAIL = 'hello@calcbasis.com';

/**
 * Public MCP endpoint switch. While false, the site says that the endpoint opens soon and shows the
 * connection settings as a preview. True since the public beta opened (2026-12-16).
 */
export const MCP_LIVE = true;

export const MCP_ENDPOINT = 'https://mcp.calcbasis.com/mcp';
