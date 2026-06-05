export class ReauthRequiredError extends Error {
  constructor(message = "Broker session requires re-authentication") {
    super(message);
    this.name = "ReauthRequiredError";
  }
}
