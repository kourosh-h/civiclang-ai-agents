# 11 · Inkwell: one editor, online and on the Mac

## The idea

The owner should be able to change any text of the platform without touching code, and no change should
ever be lost. Inkwell does this in two ways that follow the same rules:

| | Inkwell online | Inkwell for Mac |
|---|---|---|
| Where it runs | Inside each live site, behind the owner sign-in | A desktop app on the owner's Mac |
| What it edits | The live course, site pages, legal pages, e-mails and the root page | The content and page files in the site folders on the Mac, before an update goes live |
| Who can change things | Owner publishes; editors and AI helpers only suggest | The owner, on their own computer |
| Safety net | Every publish is a numbered edition; undo publishes the earlier text again | A locked backup before every save; any earlier version can be opened, compared and restored |
| AI | The owner's own AI app, through a connector, sends drafts as suggestions | The owner's own AI, through the AI app already signed in on the Mac or an own key; or off |
| Going live | Publishing is the live step | Never; going live stays a separate, reviewed deploy step |

The two together cover the daily work (fix a word on the live site in seconds) and the larger work (rewrite
a set of pages on the Mac, check them, and ship them with the next update).

## Inkwell online: features

- **Edit the words right on the page.** Open any page, click a text and type. The change then goes through
  the same publish step as every other change.
- **Lesson and citizenship editors.** Every lesson, exercise, word and citizenship unit has a form with the
  right fields, so the structure of a lesson cannot break.
- **Site pages, legal pages and e-mails.** Every page text, including the root page that picks the language,
  is editable in the same place.
- **Import.** Word, LaTeX, Markdown or plain text is turned into course content; LaTeX is shown with a live
  preview before it is accepted.
- **Suggest, approve, publish, undo.** Editors and AI helpers suggest; only an owner publishes. Each publish
  is a numbered edition with who and why, and undo publishes the earlier text as one more edition, so
  nothing is ever deleted.
- **Team and roles.** Owner, editor and viewer rights per person, with an activity log. Data access is a
  separate right.
- **Site designer.** Menu order, page sections and the look are changed with the same publish and undo.

A teaching version of the suggest and publish flow, with tests, is in
[`workflows/suggest-publish/`](../workflows/suggest-publish/).

## Inkwell for Mac: features

Version 1.1.0, for macOS 13 or newer on Apple silicon and Intel Macs.

- **Pick a site, then a file.** The app opens the Swedish or Finnish site folder, or the root site
  (civiclang.com, its pages only, new in 1.1.0), and lists its course files and site pages, with a filter.
- **Texts, not code.** A page opens as a list of its texts in page order (headings, paragraphs, links,
  search-result texts, screen-reader labels). Tags, links and layout stay exactly as they are. A course file
  opens as a form. Preview and source views are one click away.
- **Review before save.** Saving first shows every changed text, old and new, and asks once.
- **A locked backup before every save.** The backup is kept outside the site folders and is never changed
  or deleted by the app.
- **History.** Every earlier version of a file can be opened, compared with the file on disk and used
  again, which then goes through the same review.
- **Search everything.** One search box (⌘K) finds a word in every lesson, word list and page.
- **Live refresh.** The app watches the folder, so a change made by another tool appears at once.
- **My AI panel.** Check the language, make a text clearer, explain an item or ask for ideas. The AI sees
  only the open item. Its answer is a proposal: nothing changes until the owner presses Apply, and the
  change still goes through review before save.
- **Three AI settings.** The AI app already signed in on this Mac (the owner's own account), the owner's
  own API key kept in the Mac Keychain, or Off. The app works fully without AI.

### What the Mac app will not do

| Rule | Why |
|---|---|
| Opens only course files and site pages | Code, settings and the database stay out of reach |
| Never touches learners' data | An editor has no reason to see it |
| Never puts anything online | Going live stays one reviewed step, run by the owner |
| Never deletes a backup | A wrong save can always be undone |

```mermaid
flowchart LR
    O([Owner]) --> F[Open a file<br/>texts only]
    F --> E[Edit, or Apply<br/>an AI proposal]
    E --> R{Review<br/>before save}
    R -->|Cancel| F
    R -->|Save| B[(Locked backup<br/>of the old file)]
    B --> W[File saved<br/>in the site folder]
    W -.->|later, separate step| D[Reviewed deploy<br/>run by the owner]
```

## Built with

Swift with the macOS frameworks AppKit and WebKit, plus Keychain services for the key. The editor itself is
plain HTML, CSS and JavaScript with no outside packages. The two fonts, Young Serif and Public Sans, are
used under the SIL Open Font License. The app's code stays private, like the site code; the pictures in
[`screenshots/inkwell-mac/`](../screenshots/inkwell-mac/) were taken from a test copy of the sites with
invented changes and a demo AI answer.
