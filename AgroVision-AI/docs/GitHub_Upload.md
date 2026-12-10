# Upload the clean source to GitHub

1. Extract `AgroVision-AI-GitHub.zip`.
2. Open or create your GitHub repository.
3. Choose **Add file > Upload files** and upload the contents of the extracted
   `AgroVision-AI` folder. Upload the project files, not only the ZIP archive.
4. Include `.gitignore`, `.gitattributes`, and `.env.example`; these are intentional
   repository files. The environment examples contain no real provider credentials.
5. Commit the uploaded files with a description of the project.

The archive includes the source code, trained model, evaluation evidence,
documentation, screenshots and desktop build instructions. It excludes private
`.env` files, local databases, logs, temporary files, Git internals, Python virtual
environments, node_modules and compiled Windows distributions.

Supply your own Gemini key only through local desktop settings or a deployment
secret store. Never commit it to GitHub or paste it into source code. Removing a
saved key does not revoke the key at Google; rotate any key previously shared.

Review `Licenses.md` before making the model and evaluation images public, since
the original archive did not include the dataset's redistribution terms.
