// Eleventy build for the notebook portfolio.
// Step 1: every page passes through unchanged and keeps its current address.
export default function (eleventyConfig) {
  // Images, fonts, notebook.css and notebook.js are copied as they are.
  eleventyConfig.addPassthroughCopy("assets");

  // Keep flat addresses: beeline.html stays beeline.html (Eleventy's default would be beeline/index.html).
  eleventyConfig.addGlobalData("permalink", () => (data) => `${data.page.filePathStem}.html`);

  // Workflow, README and build files are never published.
  eleventyConfig.ignores.add("README.md");
  eleventyConfig.ignores.add(".github/**");
}

export const config = {
  dir: { input: ".", output: "_site" },
  // HTML pages are read as plain HTML for now. Templates arrive in step 3.
  htmlTemplateEngine: false,
  markdownTemplateEngine: "njk",
};
