.PHONY: all check

all: mgree_bib.html

# mgree_bib.html = _templates/bib_head.html + bibtex2html body + _templates/bib_foot.html
#
# The footer's page number (@PAGES@) is ceil(#entries / 6).
mgree_bib.html: mgree.bib _templates/bib_head.html _templates/bib_foot.html
	TMPDIR="." bibtex2html -nodoc -noheader -nofooter -o mgree mgree.bib
	-rm mgree.html
	sed -E -e 's|<h1>mgree\.bib</h1>||' \
	       -e 's|<a name="([^"]+)"></a><pre>|<pre id="\1">|g' \
	       -e 's|mgree\.html#|papers.html#|g' \
	       mgree_bib.html >mgree_bib.body
	n=$$(grep -c '<pre id=' mgree_bib.body); \
	  pages=$$(( (n + 5) / 6 )); \
	  { cat _templates/bib_head.html mgree_bib.body; \
	    sed "s|@PAGES@|$$pages|" _templates/bib_foot.html; } >mgree_bib.html
	rm mgree_bib.body

check:
	python3 .github/check_pages.py index.html papers.html mgree_bib.html
