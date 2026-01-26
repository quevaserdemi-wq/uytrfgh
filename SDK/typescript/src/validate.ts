// TODO: Bind to OpenAPI-generated client after `npm run generate`.
// Intentionally spec-first: no direct imports from generated code until it exists.
export async function validate(
  client: unknown,
  input: unknown,
): Promise<unknown> {
  void client;
  void input;
  throw new Error("validate is not wired to generated client yet.");
}
