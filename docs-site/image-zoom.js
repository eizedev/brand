/*
 * Image zoom for the documentation sites, without dependencies. Its styles are in site.css: a site with a
 * strict Content-Security-Policy blocks styles a script adds.
 *
 * A click or a tap on an image of a page opens it alone in a native <dialog>, at up to its own size;
 * turning a phone gives it the wider side, and pinch zoom works on it as on the page. The close button,
 * Escape, a click beside the image and the browser's back close it, and the focus returns to the image.
 *
 * The image itself becomes the button. An element around it would change the page's layout (a width in
 * percent, an SVG without a size) and stay in the Tab order while a theme or a layout hides the image.
 *
 * Left alone: an image without alt text, in a link, a button or another control, and in an element with
 * the class no-zoom. A link around an image that leads to an image file of the same site opens that file
 * in the dialog.
 */
(() => {
    if (window.__imageZoom) {
        return;
    }
    window.__imageZoom = true;

    const IMAGES = '.md-content article img[alt]:not([alt=""], .image-zoom, .twemoji)';
    const SKIP = "a, button, label, summary, .no-zoom";
    const IMAGE_FILE = /\.(?:avif|gif|jpe?g|png|svg|webp)$/i;

    let dialog = null;
    let opener = null;
    // a history entry of its own while open: the browser's back closes the image, not the page
    let entry = false;
    let address = "";
    // set while the close handler takes that entry back
    let leaving = false;

    function markImages() {
        for (const img of document.querySelectorAll(IMAGES)) {
            if (!img.closest(SKIP)) {
                img.classList.add("image-zoom");
                img.setAttribute("role", "button");
                img.setAttribute("aria-haspopup", "dialog");
                img.tabIndex = 0;
            }
        }
    }

    // what a click or a key on `target` opens: the element that gets the focus back, the file and its text
    function pictureAt(target) {
        const img = target.closest("img.image-zoom");
        if (img) {
            // the file in use, also of a <picture>, without the theme's #only-light or #only-dark
            const file = new URL(img.currentSrc || img.src);
            file.hash = "";
            return { from: img, file: file.href, alt: img.alt };
        }
        const link = target.closest(".md-content article a[href]:not([download], [target])");
        const inside = link && link.querySelector("img");
        if (inside && inside.alt && !inside.closest(".no-zoom") && link.origin === location.origin && IMAGE_FILE.test(link.pathname)) {
            return { from: link, file: link.href, alt: inside.alt };
        }
        return null;
    }

    function dialogElement() {
        if (dialog && dialog.isConnected) {
            return dialog;
        }
        dialog = document.createElement("dialog");
        dialog.className = "image-zoom";
        const close = document.createElement("button");
        close.type = "button";
        close.setAttribute("aria-label", "Close");
        close.textContent = "×";
        close.addEventListener("click", () => dialog.close());
        dialog.append(close, document.createElement("img"));
        // a click beside the image lands on the dialog itself
        dialog.addEventListener("click", (e) => {
            if (e.target === dialog) {
                dialog.close();
            }
        });
        // the site's shortcuts (the next page, the search) would work on the page behind it
        dialog.addEventListener("keydown", (e) => e.stopPropagation());
        dialog.addEventListener("close", () => {
            if (entry) {
                entry = false;
                leaving = true;
                history.back();
            }
            if (opener && opener.isConnected) {
                opener.focus({ preventScroll: true });
            }
        });
        document.body.append(dialog);
        return dialog;
    }

    function open({ from, file, alt }) {
        const box = dialogElement();
        // a new element: the old one would show the previous picture until the file has loaded
        const big = document.createElement("img");
        box.querySelector("img").replaceWith(big);
        big.src = file;
        big.alt = alt;
        box.setAttribute("aria-label", alt);
        opener = from;
        box.showModal();
        history.pushState({ imageZoom: true }, "");
        entry = true;
        address = location.href;
    }

    // capturing: before the site's own listener (instant navigation), which would follow a link
    document.addEventListener("click", (e) => {
        // with a modifier or another button, a link opens its file in a new tab as usual
        if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) {
            return;
        }
        const picture = pictureAt(e.target);
        if (picture) {
            e.preventDefault();
            e.stopPropagation();
            open(picture);
        }
    }, true);

    document.addEventListener("keydown", (e) => {
        if ((e.key === "Enter" || e.key === " ") && e.target.matches("img.image-zoom")) {
            e.preventDefault();
            open(pictureAt(e.target));
        }
    });

    // The capturing listener runs before the site's own (instant navigation), which in Firefox and Safari
    // scrolls to the top when the tap came right after a scroll: the back that closes the image, or the one
    // the close handler sends, stays here. A jump to another page closes the image and goes on.
    window.addEventListener("popstate", (e) => {
        if (leaving) {
            leaving = false;
            e.stopImmediatePropagation();
        } else if (dialog && dialog.open) {
            if (location.href === address) {
                e.stopImmediatePropagation();
            }
            entry = false;
            dialog.close();
        }
    }, true);

    // the instant navigation swaps the content without a reload
    let queued = false;
    new MutationObserver(() => {
        if (!queued) {
            queued = true;
            requestAnimationFrame(() => {
                queued = false;
                markImages();
            });
        }
    }).observe(document.body, { childList: true, subtree: true });
    markImages();
})();
