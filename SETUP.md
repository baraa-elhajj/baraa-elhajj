# Setup (about 5 minutes)

1. On GitHub, create a **public** repository named exactly like your username.
2. Unzip these files into it, keeping the `.github` folder (it is hidden on some systems).
3. Fill in your details (Python 3.10 or newer):

   ```bash
   python scripts/setup.py --name "Jane Doe" --username janedoe \
       --email jane@example.com --website janedoe.dev --linkedin janedoe
   ```

4. Commit and push to `main`.
5. Open **Actions → Update profile → Run workflow**. This fills the stats cards and recent activity.
   If the push step is refused, enable **Settings → Actions → General → Workflow permissions → Read and write**.

## Customizing

- Typing lines and banner colors: `scripts/banner.py`, then `python scripts/banner.py "Your Name"`.
- Card colors and number of activity items: `scripts/update_profile.py`.
- The stats cards count public repositories. Private contributions are only included in the yearly total
  if you turn on private contributions in your GitHub profile settings.
