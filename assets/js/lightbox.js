  (function () {
    var lightboxSelector = '.post-content img, article.post-single .entry-cover img';
    var gallerySelector = '[data-lightbox-gallery]';
    var swipeMinPx = 48;
    var narrowGalleryQuery = '(max-width: 600px)';

    function isLightboxImage(img) {
      return img && img.matches(lightboxSelector) && !img.closest('a');
    }

    function galleryImages() {
      return Array.prototype.filter.call(document.querySelectorAll(lightboxSelector), function (img) {
        return isLightboxImage(img) && img.closest(gallerySelector);
      });
    }

    function createChevron(direction) {
      var ns = 'http://www.w3.org/2000/svg';
      var svg = document.createElementNS(ns, 'svg');
      svg.setAttribute('viewBox', '0 0 24 24');
      svg.setAttribute('aria-hidden', 'true');
      svg.setAttribute('focusable', 'false');
      var path = document.createElementNS(ns, 'path');
      path.setAttribute('d', direction === 'prev' ? 'M15 5l-7 7 7 7' : 'M9 5l7 7-7 7');
      svg.appendChild(path);
      return svg;
    }

    function createNavButton(direction, label, onClick) {
      var button = document.createElement('button');
      button.type = 'button';
      button.className = 'ssy-lightbox-nav ssy-lightbox-nav--' + direction;
      button.setAttribute('aria-label', label);
      button.appendChild(createChevron(direction));
      button.addEventListener('click', onClick);
      return button;
    }

    function openLightbox(opened) {
      var gallery = !!opened.closest(gallerySelector);
      var list = gallery ? galleryImages() : [opened];
      var index = list.indexOf(opened);
      var img = opened;
      var renderedWidth = 0;
      var loader = null;
      var overlay = document.createElement('div');
      overlay.className = gallery ? 'ssy-lightbox ssy-lightbox--gallery' : 'ssy-lightbox';
      overlay.setAttribute('role', 'dialog');
      overlay.setAttribute('aria-modal', 'true');
      overlay.tabIndex = -1;
      var big = document.createElement('img');
      big.tabIndex = 0;
      var capEl = null;
      var prevButton = null;
      var nextButton = null;
      if (gallery) {
        prevButton = createNavButton('prev', '이전 그림', function () { go(-1); });
        nextButton = createNavButton('next', '다음 그림', function () { go(1); });
        overlay.appendChild(prevButton);
      }
      overlay.appendChild(big);
      if (gallery) overlay.appendChild(nextButton);

      function showSource() {
        if (loader) {
          loader.onload = null;
          loader.src = '';
          loader = null;
        }
        var thumbSrc = img.currentSrc || img.src;
        var cover = img.closest('figure.entry-cover');
        big.alt = img.alt || '';
        if (cover) {
          big.src = cover.dataset.lightboxSrc || thumbSrc;
          return;
        }
        big.src = thumbSrc;
        var fullSrc = img.dataset.lightboxSrc;
        if (fullSrc && fullSrc !== thumbSrc) {
          loader = new Image();
          loader.onload = function () { big.src = fullSrc; };
          loader.src = fullSrc;
        }
      }

      function showCaption() {
        var fig = img.closest('figure');
        var cap = fig && fig.querySelector('figcaption');
        var text = cap && cap.textContent.trim();
        if (!text) {
          if (capEl) capEl.remove();
          capEl = null;
          overlay.removeAttribute('aria-labelledby');
          overlay.setAttribute('aria-label', img.alt || '이미지 확대');
          return;
        }
        if (!capEl) {
          capEl = document.createElement('div');
          capEl.className = 'ssy-lightbox-caption';
          capEl.id = 'ssy-lightbox-caption';
          big.after(capEl);
        }
        capEl.textContent = '';
        if (gallery) {
          cap.childNodes.forEach(function (node) { capEl.appendChild(node.cloneNode(true)); });
        } else {
          capEl.textContent = text;
        }
        overlay.removeAttribute('aria-label');
        overlay.setAttribute('aria-labelledby', capEl.id);
      }

      function show() {
        img = list[index];
        renderedWidth = img.getBoundingClientRect().width;
        var focused = document.activeElement;
        showSource();
        showCaption();
        if (gallery) {
          prevButton.hidden = index === 0;
          nextButton.hidden = index === list.length - 1;
          if (focused && focused.hidden) big.focus({ preventScroll: true });
        }
        fitImage();
      }

      function go(step) {
        var next = index + step;
        if (next < 0 || next >= list.length) return;
        index = next;
        show();
      }

      function cycleFocus(step) {
        var stops = [prevButton, big, nextButton].filter(function (el) { return el && !el.hidden; });
        var at = stops.indexOf(document.activeElement);
        var target = at < 0 ? big : stops[(at + step + stops.length) % stops.length];
        target.focus({ preventScroll: true });
      }

      function fitImage() {
        if (!big.naturalWidth) return;
        // 폭의 정본은 바탕의 실제 안쪽 폭이다. 데스크톱에서 바탕은 scrollbar-gutter로 스크롤바 자리를
        // 미리 두므로, 세로 스크롤바가 생겨도 이 값이 바뀌지 않는다. CSS 그림 최대 폭(max-width: 100%)도
        // 같은 안쪽 폭을 따른다.
        var overlayStyle = getComputedStyle(overlay);
        var boxWidth = overlay.clientWidth
          - parseFloat(overlayStyle.paddingLeft) - parseFloat(overlayStyle.paddingRight);
        var boxHeight = overlay.clientHeight
          - parseFloat(overlayStyle.paddingTop) - parseFloat(overlayStyle.paddingBottom);
        // 갤러리 모드: 넓은 폭은 그림 양옆 단추 열(단추 폭 + 간격)을, 좁은 폭은 캡션 아래 단추 줄 높이를 뺀다.
        var navHeight = 0;
        if (gallery && window.matchMedia(narrowGalleryQuery).matches) {
          var navButton = prevButton.hidden ? nextButton : prevButton;
          navHeight = navButton.offsetHeight + parseFloat(getComputedStyle(navButton).marginTop);
        } else if (gallery) {
          boxWidth -= 2 * (parseFloat(overlayStyle.gridTemplateColumns) + parseFloat(overlayStyle.columnGap));
        }
        if (!boxWidth || !boxHeight) return;
        var ratio = big.naturalHeight / big.naturalWidth;
        var captionHeight = capEl ? capEl.offsetHeight + parseFloat(getComputedStyle(capEl).marginTop) : 0;
        var availableHeight = Math.min(boxHeight * 0.88, boxHeight * 0.94 - captionHeight - navHeight);
        // 원본(data-lightbox-src)이 오는 그림은 썸네일의 자연 폭에 걸리지 않고 처음부터 최종 크기 자리를 잡는다.
        var naturalLimit = img.dataset.lightboxSrc ? Infinity : big.naturalWidth;
        // 화면에 통째로 맞춘 폭이 본문에서 보이던 폭의 1.5배보다 작고, 높이에 맞춘 폭이 안쪽 폭의
        // 1.5배 이상인 그림이면 높이를 화면에 맞춰 연다. 화면보다 조금만 넓게 열려 일부만 잘리는
        // 상태는 만들지 않는다. 화면보다 넓으면 왼쪽 끝에서 시작해 가로로 밀어 본다.
        // 화면에 통째로 맞춘 폭이 본문 폭 이상인 그림은 지금처럼 통째로 보인다.
        var fitWidth = Math.min(naturalLimit, boxWidth, availableHeight / ratio);
        var heightFitWidth = Math.min(naturalLimit, availableHeight / ratio);
        var width = fitWidth;
        var scroll = false;
        var wide = false;
        if (fitWidth < renderedWidth * 1.5 && heightFitWidth >= boxWidth * 1.5) {
          width = heightFitWidth;
          wide = width > boxWidth + 1;
        } else if (fitWidth < renderedWidth - 1) {
          width = Math.min(Math.max(renderedWidth, Math.min(big.naturalWidth, boxWidth)), boxWidth);
          scroll = width * ratio > availableHeight;
        }
        big.style.width = width + 'px';
        overlay.classList.toggle('ssy-lightbox--scroll', scroll);
        overlay.classList.toggle('ssy-lightbox--wide', wide);
      }
      var previousOverflow = document.documentElement.style.overflow;
      function close() {
        if (loader) {
          loader.onload = null;
          loader.src = '';
        }
        overlay.remove();
        window.removeEventListener('resize', fitImage);
        document.removeEventListener('keydown', onKey, true);
        document.documentElement.style.overflow = previousOverflow;
        document.documentElement.classList.remove('ssy-lightbox-open');
        img.focus({ preventScroll: true });
        if (gallery) img.scrollIntoView({ block: 'nearest' });
      }
      function onKey(e) {
        if (e.key === 'Escape') {
          e.preventDefault();
          close();
        } else if (e.key === 'Tab') {
          e.preventDefault();
          cycleFocus(e.shiftKey ? -1 : 1);
        } else if (gallery && (e.key === 'ArrowLeft' || e.key === 'ArrowRight')) {
          e.preventDefault();
          go(e.key === 'ArrowLeft' ? -1 : 1);
        }
      }
      // 가로로 민 동작(포인터가 8px 넘게 움직인 뒤의 click)은 닫기로 삼지 않는다.
      var downX = 0;
      var downY = 0;
      var dragged = false;
      overlay.addEventListener('pointerdown', function (e) {
        downX = e.clientX;
        downY = e.clientY;
        dragged = false;
      });
      overlay.addEventListener('pointermove', function (e) {
        if (Math.abs(e.clientX - downX) > 8 || Math.abs(e.clientY - downY) > 8) dragged = true;
      });
      overlay.addEventListener('click', function (e) {
        if (dragged) {
          dragged = false;
          return;
        }
        if (e.target.closest('.ssy-lightbox-nav, .ssy-lightbox-caption')) return;
        close();
      });
      if (gallery) {
        // 한 손가락으로 가로로 swipeMinPx를 넘게, 세로보다 크게 민 터치만 넘기고 닫지 않는다.
        // 두 손가락 동작, 화면을 확대한 상태, 넓은 그림을 가로로 밀어 보는 중에는 넘기지 않는다.
        var touchX = 0;
        var touchY = 0;
        var multiTouch = false;
        overlay.addEventListener('touchstart', function (e) {
          multiTouch = e.touches.length > 1;
          if (multiTouch) return;
          touchX = e.touches[0].clientX;
          touchY = e.touches[0].clientY;
        }, { passive: true });
        overlay.addEventListener('touchend', function (e) {
          if (e.touches.length > 0) return;
          var skip = multiTouch || overlay.classList.contains('ssy-lightbox--wide')
            || (window.visualViewport && window.visualViewport.scale > 1);
          multiTouch = false;
          if (skip) return;
          var dx = e.changedTouches[0].clientX - touchX;
          var dy = e.changedTouches[0].clientY - touchY;
          if (Math.abs(dx) > swipeMinPx && Math.abs(dx) > Math.abs(dy)) go(dx < 0 ? 1 : -1);
        }, { passive: true });
      }
      document.addEventListener('keydown', onKey, true);
      window.addEventListener('resize', fitImage);
      big.addEventListener('load', fitImage);
      document.documentElement.classList.add('ssy-lightbox-open');
      document.documentElement.style.overflow = 'hidden';
      document.body.appendChild(overlay);
      show();
      big.focus({ preventScroll: true });
    }

    function prepareLightboxImages() {
      document.querySelectorAll(lightboxSelector).forEach(function (img) {
        if (!isLightboxImage(img)) return;
        img.tabIndex = 0;
        img.setAttribute('role', 'button');
        img.setAttribute('aria-haspopup', 'dialog');
        img.setAttribute('aria-label', img.alt || '이미지 확대');
      });
    }

    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', prepareLightboxImages, { once: true });
    } else {
      prepareLightboxImages();
    }

    document.addEventListener('click', function (e) {
      if (!(e.target instanceof Element)) return;
      var img = e.target.closest(lightboxSelector);
      if (!isLightboxImage(img)) return;
      openLightbox(img);
    });

    document.addEventListener('keydown', function (e) {
      if (e.key !== 'Enter' && e.key !== ' ') return;
      if (!(e.target instanceof Element)) return;
      var img = e.target.closest(lightboxSelector);
      if (!isLightboxImage(img)) return;
      e.preventDefault();
      openLightbox(img);
    });
  })();
