# Anonymous review release

The main branch is an identified scientific record. It contains author metadata,
identified TeX sources, and identified binary PDFs. It must not be used directly
as the source of a double-blind repository mirror. Text-redaction services cannot
reliably anonymize binary PDFs, so an identified manuscript can disclose the
authors even when surrounding text is redacted.

Use a dedicated private review-source repository or equivalent review-only
package. A separate branch is sufficient only when the anonymization service is
explicitly configured to read that branch rather than the repository default.
Include the reviewer-facing code, data, anonymous sources, and the anonymous PDFs
`paper/qai2026/main_6page_anonymous.pdf` and
`paper/qai2026/main_anonymous.pdf`. Exclude the identified PDFs
`paper/qai2026/main_6page.pdf` and `paper/qai2026/main.pdf`, together with any
other binary artifact that contains author metadata.

Anonymous GitHub currently anonymizes text files only and serves binary files
unchanged. It also does not support individual files larger than 8 MB. The
handoff validator enforces the size limit and checks both anonymous PDFs for
identifying text and metadata, but the mirror configuration still needs a final
human check.

Before sharing the mirror, verify it in a signed-out browser. Confirm that the
mirror points to the intended submission commit, that every advertised artifact
is accessible, and that names, affiliations, email addresses, ORCIDs, owner URLs,
local filesystem paths, and identifying PDF metadata are absent. Keep the source
repository private throughout double-blind review unless the venue explicitly
permits otherwise.
