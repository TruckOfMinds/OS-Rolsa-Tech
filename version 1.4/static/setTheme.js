/**
 * @desc creates a dict of all cookies to find the desried cookie.
 * @param {string} cookie @desc the desired cookie.
 * @returns cookie value if present, null otherwise.
 */
function getCookie(cookie) {
    const cookies = document.cookie.split(';');
    let cookieDict = {};
    cookies.forEach((c) => {
        const cookieKV = c.trim().split('=');
        cookieDict[cookieKV[0]] = cookieKV[1];
    });
    return cookie in cookieDict ? cookieDict[cookie] : null;
}


/**
 * 
 * @desc applies theme stored as a cookie or @default {string} 'Light'
 */
const theme = getCookie('theme') || 'Light';
$('html').attr('data-theme', theme);