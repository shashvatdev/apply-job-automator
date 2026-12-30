# Form notes by site

Learned from real forms. Sites change: if the page disagrees, trust the page.

**Lever** `jobs.lever.co/<company>/<id>/apply`
- If "Which location are you applying for?" exists, choose it before uploading the resume.
- Wait up to 15 s after upload. `input[name=resumeStorageId]` gets a 36-character value; if it stays empty, upload again.
- Autofill often gets the current location wrong. Retype the city and pick the suggestion.
- Success: "Application submitted!"

**Ashby** `<job>/application`
- Use the "Resume" file input, not the "Autofill from resume" one.
- The first click on Submit may only leave a text box. Press Tab first, and check the page before clicking again.
- Success: a green message.

**Greenhouse**
- Country: type `+` and the dialling code, then check that the box shows the right one. "India" can match "British Indian Ocean Territory" (+246).
- Success: "Thank you for applying".

**SmartRecruiters**
- On the job page, open the link containing `oneclick-ui`.
- Fields are in shadow DOM: click by coordinate and type. Pick the city suggestion.
- Resume: add `<input type=file id=bridgefile aria-label="bridge resume file">` to the page, find it, upload to it. Then with JS walk the shadow roots to `#spl-dropzone-file-input-1`, copy the file over with a DataTransfer, fire `input` and `change` (bubbles, composed), and remove the bridge.
- Tick the privacy box last, because the page shifts.
- Success: "Application submitted!"

**Workable** `apply.workable.com/<company>/j/<id>/apply/`
- Salary boxes take digits only. "12-15" becomes 1,215.
- Check that the resume is still attached just before Submit.
- Success: "submitted successfully".

**Keka** `<company>.keka.com/careers/applyjob/<id>`
- Upload to the first hidden file input and wait 9 s. Autofill gets country code, city, titles and end dates wrong.
- Usually has a CAPTCHA: the user finishes it.

**Rippling, Zoho Recruit**: usually end in a robot check. Fill what you can and hand over.

**Any site**
- If a JS result comes back blocked, print fewer fields.
- After navigation, check the page title before typing.
- Leave optional photo, ID number, gender and marketing boxes empty.
