"""A second reader for premium reports: Claude looks for language and content faults in a report the code has written.

The code stays the author. Claude returns a short list of edits, each edit is checked by code before it is used, and
whatever goes wrong the reader gets the code's own report. Free kundlis never come here. docs/AI_REVIEW.md"""
