import { describe, expect, it } from "vitest";
import { artifactFullUrl, getCsrfToken, setCsrfToken } from "./api";

describe("API client utilities", () => {
  it("tracks CSRF token in memory rather than localStorage", () => {
    setCsrfToken("csrf-test-token");
    expect(getCsrfToken()).toBe("csrf-test-token");
    setCsrfToken(null);
    expect(getCsrfToken()).toBeNull();
  });

  it("constructs artifact URLs cleanly", () => {
    expect(artifactFullUrl("/api/v1/artifacts/scan-123")).toMatch(/\/api\/v1\/artifacts\/scan-123$/);
  });
});
