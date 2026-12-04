.PHONY: sync

mgree_bib.html: mgree.bib
	TMPDIR="." bibtex2html mgree.bib
	sed -i -E 's|mgree\.html|papers.html|g' mgree_bib.html
	-rm mgree.html 
