# Project overview

[Open the dashboard](https://spnecer.github.io/videos/board/) · [Open Project 2, View 1](https://github.com/users/Spnecer/projects/2/views/1)

Click a progress segment to filter by status. Combine it with a label or search, then select **Open board** to send the filter query to GitHub. Results can differ because GitHub applies its own search rules. Select any ticket to read its details. The percentage counts completed tickets across the whole loaded view.

## Choose a data source

- **Demo data** appears only after choosing **Try demo**. When GitHub requires authentication the dashboard shows **Disconnected**. All examples are fictional. Signing in on github.com does not authenticate the separate API request from Pages.
- **Local file** shows a snapshot. In GitHub, use the menu next to the view name and choose [Export view](https://docs.github.com/en/issues/planning-and-tracking-with-projects/managing-your-project/exporting-your-projects-data). On the dashboard choose **Connect board** and select the TSV. Include Title, Status, Labels and URL where possible. The file stays in the tab and disappears on reload. Opening links sends the selected URL or filters to GitHub.
- **Live board** uses the [view items API](https://docs.github.com/en/rest/projects/items#list-items-for-a-user-project-view) and refreshes every two minutes while the tab is visible. Use the local helper for a project that requires authentication. A failed refresh keeps the last successful result marked as stale.

## Show a live view on Pages

Start the local helper below and keep it open. On the [dashboard](https://spnecer.github.io/videos/board/) choose **Connect live** or use [the live link](https://spnecer.github.io/videos/board/#live). Allow local access if prompted. The dashboard displays a local frame that runs the signed-in GET requests on your computer. Only ready and disconnect messages pass between the two pages. No GitHub token or ticket list goes to the public site.

If your browser blocks the frame, choose **Open locally**. You can also open the local dashboard directly. Closing the helper stops refreshes. Each visitor needs their own access.

## Run locally with GitHub CLI

Use Node.js 22 or newer and a recent [GitHub CLI](https://cli.github.com/) with access to the project and its repositories. On Windows double-click **Open Board.cmd** in this folder. Review GitHub CLI's requested permissions during login.

Alternatively, run these commands from the repository root.

```sh
gh auth login --hostname github.com --web --scopes read:project
node source/board/start.mjs
```

Open [the local dashboard](http://127.0.0.1:48127/). If already signed in, skip login and add project read access if needed with `gh auth refresh --hostname github.com --scopes read:project`. In the standalone Windows copy, the launcher uses the bundled CLI. For a manual start from that folder use `node start.mjs`.

The helper serves files from `docs/board` or the standalone `board` directory. Only the local helper calls GitHub CLI. It reads the project's fields and saved view with GET, follows pagination, and returns ticket data to the local page. The API token stays with GitHub CLI. To stop the helper press Ctrl+C. Keep tokens, exports and real private tickets out of the public repository.
