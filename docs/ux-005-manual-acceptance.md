# UX-005 clean-install acceptance

## Check without transferring sporting data

1. Use a fresh checkout and empty external cache. Leave all three match lists unset. Launch with `.\run.bat` or `bash run.sh`. Verify the path in **SB.1**, select match **1925299**, and use **Eco** in **SB.3**. Catalog metadata requires connectivity on first use.
2. In **F1.E · Data Explorer**, select **Match metadata** and choose **Download Match metadata**. Verify the match, teams, filename, size or unknown-size notice, official source, revision and destination in **Confirm download**. Check readability and use Tab and Shift+Tab to move between **Cancel** and **Confirm**.
3. Activate **Cancel**. Reopen and try Esc, the X and a click outside separately. The selection should stay in place. Rerun the page and confirm that no original, partial file, transfer receipt or lock appeared.
4. Check **Prepare XY download** in F1.2 and the events button in F1.3. Dismiss any review. F1.4 should explain the missing inputs and keep full Pose preparation disabled. Stop here unless authorized to transfer data.

## Only with separate live acquisition permission

5. Follow the [six-file procedure](data-integrity.md#interactive-downloads). Check the reference revisions and hashes before confirming. After each **Confirm**, verify the result, one external original and one matching download receipt. Rerun and check that no transfer repeats.
6. Verify that F1.4 requires successful sample analysis in this session. Inspect the approved sample counts and SCI-008 warning. Prepare the full ZIP, verify the immutable source and SHA-256, then cancel once. Only a fresh **Confirm** may start the transfer. Check ZIP validation and the receipt. Stop without building indexes or running further analysis.
