
/**
 * @function
 * @desc gets the current theme and switches the 
 *  data-theme to the opposite theme.
 */
$('#themer').mouseup(() => {
    const theme = getCookie('theme') || 'Light';
    let newTheme = theme;
    switch (theme) {
        case 'Light':
            newTheme = 'Dark';
            break;
        case 'Dark':
            newTheme = 'Light';
            break;
    };
    // set the new theme
    $('html').attr('data-theme', newTheme);
    document.cookie = `theme=${newTheme}; SameSite=none; path=/; secure`
    console.log(theme, newTheme, $('html').attr('data-theme'));
});

$('menu').click(() => {
    $('ui.sidebar').sidebar('toggle')
})

if (getCookie('toResults') == 'True') {
    document.getElementById('carbon').scrollIntoView({behavior: 'instant', block: 'start'});
    document.cookie = 'toResults=False; SameSite=none; path=/; secure'
}