#!/bin/sh
# Adapts dist/ to the review address https://iarcbioinfo.github.io/ccg-website/ and asks search engines to ignore it.
# Run once after each build. Remove at launch, when the site moves to the root of its own domain.
set -eu
cd "$(dirname "$0")/.."
export BASE=/ccg-website
find dist -type f \( -name '*.html' -o -name '*.css' \) -exec perl -pi -e '
  s{((?:href|src|srcset|poster)="|content="0;url=|url\()/(?!/)}{$1$ENV{BASE}/}g;
  s{, /_astro/}{, $ENV{BASE}/_astro/}g;
  s{<head>}{<head><meta name="robots" content="noindex">};
' {} +
# Every page must be adapted: an address left at the root would leave the review site.
! grep -rnoE '(href|src|srcset|poster)="/[^"]{0,60}' dist --include='*.html' | grep -v "=\"$BASE/"
