BOOK ?= UYM-003

.PHONY: build clean

build:
	cd books/$(BOOK) && latexmk -r ../../latexmkrc -pdf main.tex

clean:
	cd books/$(BOOK) && latexmk -r ../../latexmkrc -C
