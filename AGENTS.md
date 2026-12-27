# CCG website

Static Astro site for the Computational Cancer Genomics team and the Rare Cancers Genomics initiative (IARC-WHO). It will replace the WordPress site at rarecancersgenomics.com. Its main address will be computationalcancergenomics.com; rarecancersgenomics.com will forward to it. Agents make changes; people judge the result in a preview.

## Second Brain Memory

Vault role: `work/control`
Entry note: `[[ccg-website-replacement]]`

Resolve the vault root from global instructions. If it is unknown or unreadable, stop and ask the user to configure it; do not guess a path or create a vault.

Read the vault `AGENTS.md`, then the entry note and only task-relevant linked or vault-routed notes.

## Commands

- `npm ci`, then `npm run dev` for a live preview, `npm run build` for the final site in `dist/`.
- `npm run build` validates all content. A missing or misspelled field stops the build.

## Where content lives

| Change | File |
|---|---|
| News post | `src/content/news/YYYY-MM-DD-short-title.md` (`title`, `date`, optional `cover`). Without a cover the title is set as type on a colour field. The file name sets the address, so never rename a published post. |
| Person | `src/data/people.yaml` (`order` sets the position within `team` or `collaborator`). Without `photo`, initials are shown. |
| Publication | `src/data/publications.yaml`, one entry per paper (`id` = PMID, `order`, `title`, `url`, `citation`, `year`, `groups`, optional `highlight: true` for Latest Highlights, also shown on the home page). Within a year, papers follow `order`. Check the record in PubMed; never write a citation from memory. |
| Conferences, boards, committees | `src/content/pages/contributions.md` |
| Project | `src/content/projects/*.md`; `summary` is the one short line on its coloured tile (home and Projects pages, at most 110 characters); longer text goes on the project's own page. Nicolas Alcala's project is called "Evolution of Cancer Ecosystems" everywhere (decided 2026-12-22), not "Cancer Ecology and Evolution". Its picture is the file of the same name in `src/assets/art/`, its colour field is set in `src/styles.css`. |
| Home page | `src/data/home.yaml` |
| Vacancies, alumni, tools, datasets, networks | `src/content/pages/*.md` |
| Event photos | `src/data/gallery.yaml` |

Images go in `src/assets/media/`, at most 2000 px, without metadata. Astro creates the web sizes. Documents keep their published address under `public/wp-content/uploads/`.

## Rules

- Change scientific text only when asked. Do not correct or modernise it on your own initiative; report the problem instead.
- Give both names, Computational Cancer Genomics and Rare Cancers Genomics, equal prominence.
- No analytics, external fonts, third-party scripts, CMS or new dependency without explicit approval.
- Keep published addresses working; add moved ones to `redirects` in `astro.config.mjs`.
- Before showing a change: build, then check the page at desktop and phone widths.
- Every push to `main` publishes. Do not push, publish or deploy without explicit approval.

## Publishing

`.github/workflows/publish.yml` builds the site and publishes it with GitHub Pages after each push to `main`. A failed build leaves the published version unchanged. To undo a change, revert its commit and push.

During the team's review the site is at https://iarcbioinfo.github.io/ccg-website/, hidden from search engines. `scripts/review-version.sh` adapts the links to that subfolder.

At launch:

1. Remove `scripts/review-version.sh` and its step in the workflow.
2. Verify computationalcancergenomics.com for the GitHub organisation, set it as the custom domain of the repository, then point the domain and its `www` to GitHub Pages at OVH. Do not change the mail (MX) records.
3. Make rarecancersgenomics.com forward every address, `/lungnenomics/` included, to the same address on the main domain. Papers cite it in `http://` and `https://` form. OVH's simple domain redirection does not accept `https://`, so use a permanent redirect in a `.htaccess` file on the OVH hosting, in a new folder beside WordPress.
4. Test the addresses in `redirects`, both domains, `www`, `http://` and addresses without a final `/`.

## Design

The colours come from the team's own pictures: mint, lilac and violet from the two logos, night blue from the circos plot, every other colour from the tumour tile map.

- Colours, type and shared layout are defined in `src/styles.css`. Reuse them; do not add colours, fonts, shadows or rounded corners.
- Rubik, a sans-serif close to the lettering of the CCG logo, is the only font. No serif. Nothing smaller than 16 px, reading text at most 44rem wide (40rem in long articles), page content at most 82rem.
- Mint pages, flat colour bands, square corners, no white pages. Pictures are the team's own tissue, figures and photos, never stock or generated images.
- Every page, the home page included, has the same header: both logos top left, menu right. They keep equal prominence there and in the footer. No logos in the first screen.
- The first screen is `src/components/Spots.astro`: the H&E section with its spots, which lift off the tissue into clusters, then into an ecosystem network (one disc per tissue type; orange links for types that touch more often than expected, blue for less). The three views loop by themselves. Keep the pause button, the stop when someone picks a view, and no movement for people who ask for less motion. It is the only animation. The colours are tissue types. No explanatory text under the buttons.
- The first screen's sentence ("... of rare and aggressive cancers") merges the two taglines of the old site. Keep it.
- `scripts/spots-umap.py` recomputes the cluster positions and `scripts/spots-network.py` the network, both stored in `tumour-spots.json` (run them only if the spots or the tissue picture change). The network follows the principle of the cell interaction networks of the Evolution of Cancer Ecosystems project, but shows contacts on this one picture, not cell signalling. Do not put the team's unpublished networks on the site without their agreement.
- `src/assets/art/` holds pictures redrawn or cut from the team's material: `circos-disc.png` from the old home page; `tumour-*` from the Image-based AI figure (the spots are its tile map resampled, not Visium data); `visium.svg` and `evolution-*` from the Evolution figures; `tumormap.svg` and `lungnenomics` from the lung TumorMap; `mesomics.svg` from the project logo; `histology-strip` and `image-based-ai` from the tissue mosaic.
- The TumorMap and tumour artwork are illustrations. Do not caption them as results.

## Migration

`migration/import.py` rebuilds content from the WordPress backup and overwrites edits; use it only for the final re-import before launch. `migration/verify.py` compares the build with the backup. Three differences are expected: WordPress's automatic news teaser on the home page, and repeated listings of the same paper on the publications page, which are merged into one entry, and the sentence that names the Evolution of Cancer Ecosystems project. Remove `migration/` after launch.
