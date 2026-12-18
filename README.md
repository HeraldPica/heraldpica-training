# HeraldPica Training

Inspect entry points shared by the OCR, language and vision-language projects without submitting a training job.

Check out heraldpica-ocr, heraldpica-charset, heraldpica-lm and heraldpica-vlm as siblings. Install their dependencies before running the offline checks. The checker does not dispatch jobs.

## Local checks

Use Python 3.11 in a virtual environment.

```sh
python scripts/offline_check.py
```

These checks exercise software behavior. They do not establish production performance.

## License

[Apache License 2.0](LICENSE) applies to the code. External resources are subject to their own terms.

[Explore HeraldPica](https://github.com/HeraldPica/heraldpica)
