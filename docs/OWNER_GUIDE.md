# Guide for the owner of the site

The start of the site is explained in the [README](../README.md). To put it online read [AZURE.md](AZURE.md).

## 1. Add your own model file

`bash start.sh` downloads the model from the GitHub release. You can also take it out of the zip from Kaggle:

```bash
unzip -j ~/Downloads/OmniNetLG_webapp.zip "omninet_lg.onnx*" model_info.json -d model
.venv/bin/python manage.py check_model ~/Pictures/leaf.jpg
```

## 2. Make your admin account

```bash
.venv/bin/python manage.py createsuperuser
```

Sign in on the site. The account menu (top right) then shows two more pages:

- **Numbers of the site**: checks per day, most common answers, mistakes that users report.
- **Admin**: all photos, answers and contact messages.

## 3. What the site can do

| Page | What it does |
|---|---|
| Home, Check a leaf | Take or choose up to five photos, trim to one leaf, name the crop |
| Result | Answer, confidence with the safe limit, warning if the class was never tested in the field, advice, three closest answers, important parts of the photo, read aloud, print or PDF, share, delete, feedback |
| My checks | History with filters, download as a table, delete |
| Plant library | All 38 classes with signs, cause, treatment and prevention, with search |
| Research | The model, the tests, the results and the limits from the paper |
| For developers | JSON interface for a phone app: `/api/v1/predict/` |
| Account | Optional. Checks made before signing up move into the account |

If the model is not sure (below the limit in `model_info.json`) the page gives no treatment advice.

## 4. Use the photos to make the model better

Your paper found that a few field photos help more than a new design. The site can collect them:

1. Users tick "My photo may be used for research".
2. A plant expert opens **Admin > Leaf checks** and sets **class checked by an expert**.
3. This command copies those photos into folders with the class names:

```bash
.venv/bin/python manage.py export_photos      # result: exports/photos/ and exports/labels.csv
```

Use only the expert label for training, not the answer of the model.

## 5. Change things

| What | Where |
|---|---|
| Disease texts, both languages | `diagnosis/knowledge.py` |
| Numbers from the paper | `diagnosis/paper.py` |
| Page texts in English | `templates/` |
| Page texts in Bangla | `locale/bn/LC_MESSAGES/django.po`, then `sudo apt install gettext` and `.venv/bin/python manage.py compilemessages` |
| Colors and fonts | top of `static/css/site.css` |
| Model file, database, email | `.env` |
| A new model | replace both files in `model/` and start again |

After a change run the tests: `.venv/bin/python manage.py test`

## 6. If something does not work

| You see | Do this |
|---|---|
| The model file is not installed yet | Do step 1 and start again. `check_model` tells which file is missing |
| `ensurepip is not available` | `sudo apt install python3-venv` and run `bash start.sh` again |
| `That port is already in use` | `PORT=8010 bash start.sh` |
| Bad Request (400) online | Your domain is missing in `ALLOWED_HOSTS` |
| CSRF verification failed online | `CSRF_TRUSTED_ORIGINS` must have the full address with `https://` |
| "Read it to me" is not shown | The device has no voice for this language |
| The computer camera does not open | Browsers allow it only on `localhost` or with HTTPS |

## 7. Before farmers use it

- A plant expert should read all texts in `diagnosis/knowledge.py`. They are general advice and were not checked by an expert yet.
- A Bangla speaker from the field should test the words.
- The site was not tested with farmers. Two options were not part of the tests in the paper: naming the crop and trimming the photo.

Fonts: Anek (SIL Open Font License). Sample photos: PlantVillage dataset (Hughes and Salathé, 2015).
