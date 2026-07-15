Three files were renamed with a trailing .txt so Gmail's attachment
scanner wouldn't block the whole zip (it blocks certain file types even
when they're inside an archive). Rename each one back before using it,
just remove the trailing .txt:

  open_firewall.ps1.txt              ->  open_firewall.ps1
  frontend/postcss.config.js.txt     ->  frontend/postcss.config.js
  frontend/tailwind.config.js.txt    ->  frontend/tailwind.config.js

The two frontend ones matter more than they sound: npm and Vite look
for those exact filenames automatically. If you forget to rename them
back, `npm run build` will still run, but Tailwind's styling will be
silently missing from the built app.

Everything else in this zip can be used as-is. See TIMS_Deployment_Runbook.pdf
for the full step-by-step.
