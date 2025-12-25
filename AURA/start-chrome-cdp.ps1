# Kill existing Chrome to free CDP port
taskkill /IM chrome.exe /F

# Launch Chrome using an existing profile to avoid sign-in prompts
# Update the profile name below if you use a different one.
$ProfileName = "Profile 13"

$args = @(
  "--remote-debugging-port=9222",
  "--profile-directory=`"$ProfileName`"",
  '--user-data-dir="C:\cdp-profile"'
)

Start-Process "C:\Program Files\Google\Chrome\Application\chrome.exe" -ArgumentList $args

