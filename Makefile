BOOK ?= UYM-003

.PHONY: build clean

build:
	cd books/$(BOOK) && latexmk -pdf main.tex

clean:
	cd books/$(BOOK) && latexmk -C
