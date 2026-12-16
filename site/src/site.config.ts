/**
 * Launch switch. While false, every page carries `noindex`. It is true now
 * that calcbasis.com is attached in cloudflare.config.ts.
 */
export const LAUNCHED = true;

export const CONTACT_EMAIL = 'hello@calcbasis.com';

/**
 * Public MCP endpoint switch. While false, the site says that the endpoint opens soon and shows the
 * connection settings as a preview. Set it to true in the same change that announces the public beta,
 * after production has been deployed and checked (docs/operations.md in the repository).
 */
export const MCP_LIVE = false;

export const MCP_ENDPOINT = 'https://mcp.calcbasis.com/mcp';
