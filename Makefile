PYTHON ?= python3

.PHONY: build validate preview package

build:
	$(PYTHON) tools/build.py

validate: build
	$(PYTHON) tools/validate.py dist/Omarchy-Neutral

preview: build
	$(PYTHON) tools/preview.py dist/Omarchy-Neutral docs/media

package: validate
	tar --sort=name --mtime=@0 --owner=0 --group=0 --numeric-owner \
		-cf dist/Omarchy-Neutral-0.1.0.tar -C dist Omarchy-Neutral
	gzip -nf dist/Omarchy-Neutral-0.1.0.tar
	cd dist && sha256sum Omarchy-Neutral-0.1.0.tar.gz > SHA256SUMS
