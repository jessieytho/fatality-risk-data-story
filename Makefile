.PHONY: all setup figures notebook demo lint clean

PY ?= python
export PYTHONPATH := src

all: setup figures   ## install deps and regenerate all static figures

setup:               ## install pinned dependencies
	pip install -r requirements.txt

figures:             ## regenerate reports/figures/*.png (deterministic, no network)
	$(PY) -m make_figures

notebook:            ## launch the interactive Plotly story
	jupyter lab notebooks/01_data_story.ipynb

demo:                ## export the interactive story to docs/index.html (GitHub Pages)
	$(PY) -m build_site

lint:                ## format + lint
	black src
	ruff check src

clean:               ## remove generated figures
	rm -f reports/figures/*.png
