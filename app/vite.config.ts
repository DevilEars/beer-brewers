import { defineConfig } from "vitest/config";

export default defineConfig({
  // Relative base so the built app works from any static host or sub-path.
  base: "./",
  test: {
    include: ["tests/**/*.test.ts"],
    environment: "node",
  },
});
