// Share row of a calculation page: copy the address, or open the share sheet of the device.
for (const row of document.querySelectorAll<HTMLElement>('.share')) {
  const { url, title } = row.dataset as { url: string; title: string };
  const copy = row.querySelector<HTMLButtonElement>('[data-share="copy"]')!;
  const device = row.querySelector<HTMLButtonElement>('[data-share="device"]')!;
  const status = row.querySelector<HTMLElement>('.share-status')!;
  const label = copy.textContent;
  let timer = 0;
  copy.hidden = !navigator.clipboard;
  copy.addEventListener('click', async () => {
    // The button says it to the eye, the status element to a screen reader.
    try { await navigator.clipboard.writeText(url); copy.textContent = 'Copied'; status.textContent = 'Link copied'; } catch { copy.textContent = status.textContent = 'Could not copy'; }
    clearTimeout(timer);
    timer = window.setTimeout(() => { copy.textContent = label; status.textContent = ''; }, 2500);
  });
  device.hidden = !navigator.share;
  // Closing the share sheet without choosing anything rejects the promise; that is not an error.
  device.addEventListener('click', () => { navigator.share({ title, url }).catch(() => {}); });
}
export {};
