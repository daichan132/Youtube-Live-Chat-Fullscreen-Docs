// The overlay's state types reference the extension repository interface.
// Permit that type graph; the web demo never imports a WXT runtime.
declare module 'wxt/browser' {
  export { browser, type Browser } from '@wxt-dev/browser';
}
