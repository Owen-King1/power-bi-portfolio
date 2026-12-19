# Automated UK property data refresh

[Run history and manual controls](https://github.com/Owen-King1/power-bi-portfolio/actions/workflows/refresh-property-data.yml) · [Workflow definition](../../.github/workflows/refresh-property-data.yml) · [Local reproduction](refresh.md)

## Schedule and manual operation

GitHub checks the sources every Monday at 06:17 UTC (06:17 GMT or 07:17 BST). This is a target start time. Publisher dates and GitHub queue times vary. A change to the workflow file on main also triggers an integration run. Data commits do not trigger the workflow.

To check a release early, open the workflow link above, select **Run workflow**, keep **main** selected and start the run. The job is restricted to main. Runs share a concurrency group and have a 30-minute timeout.

## How to review a run

Open the run summary for the trigger, result, starting commit and table coverage. Open the refresh job for individual download, validation and test logs. The [data commit history](https://github.com/Owen-King1/power-bi-portfolio/commits/main/01-property-market-intelligence/data/) records published changes. The [refresh history CSV](../data/metadata/refresh_history.csv) records each successful published check, the input revision, run link and checksum of the published manifest. DataChanged indicates whether any reporting table, lookup or map changed. Failed attempts appear in GitHub Actions only. The manifest represents the published files. A successful check without reporting changes leaves the existing manifest intact.

GitHub installs the project Python version and pinned packages on a fresh Ubuntu runner. It checks the existing manifest, runs the collectors and file builder, verifies the candidate and executes the full test suite. Only the processed CSVs, lookups, map and metadata are eligible for the data commit. A successful check adds one history row even if no reporting files changed. The write token is supplied to the push step and checkout does not persist credentials.

## Failure handling

If collection, validation or tests fail, the publication step is skipped. Inspect the first failed step. For a temporary outage, rerun from the latest main revision. For a source layout change, correct the parser and rerun the tests before publication. A concurrent update to main can reject the normal push. Start a fresh run instead of forcing an older commit onto main.

This workflow updates the GitHub files. Power BI Service scheduling is a separate deployment task.

GitHub may disable schedules after [60 days of repository inactivity](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/disable-and-enable-workflows). Review run history if the check date becomes stale.
