// Function to apply the theme attribute

(function() {
  const THEME_KEY = 'mantine-theme';


  function applyTheme(theme) {
    const themeValue = theme === 'dark' ? 'dark' : 'light';
    document.documentElement.setAttribute('data-mantine-color-scheme', themeValue);
  }

  // Check for a saved theme in localStorage
  const savedTheme = localStorage.getItem(THEME_KEY);
  if (savedTheme) {
    applyTheme(savedTheme);
    return;
  }

  // If no saved theme, check for the user's OS preference
  const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
  applyTheme(prefersDark ? 'dark' : 'light');
})();