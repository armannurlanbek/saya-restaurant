/* SAÝA — interactions
   Принципы: только transform/opacity, уважение к prefers-reduced-motion,
   никаких внешних библиотек. */
(function () {
  'use strict';

  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- Год в футере ---------- */
  var yearEl = document.getElementById('year');
  if (yearEl) yearEl.textContent = new Date().getFullYear();

  /* ---------- Навбар: смена стиля при скролле ---------- */
  var navbar = document.getElementById('navbar');
  function onScrollNav() {
    if (window.scrollY > 40) {
      navbar.classList.add('bg-porcelain/95', 'shadow-sm', 'backdrop-blur-sm');
    } else {
      navbar.classList.remove('bg-porcelain/95', 'shadow-sm', 'backdrop-blur-sm');
    }
  }
  onScrollNav();
  window.addEventListener('scroll', onScrollNav, { passive: true });

  /* ---------- Мобильное меню ---------- */
  var menu = document.getElementById('mobileMenu');
  var toggle = document.getElementById('menuToggle');
  var closeBtn = document.getElementById('menuClose');

  function openMenu() {
    menu.classList.remove('hidden');
    menu.classList.add('flex');
    document.body.style.overflow = 'hidden';
    toggle.setAttribute('aria-expanded', 'true');
  }
  function closeMenu() {
    menu.classList.add('hidden');
    menu.classList.remove('flex');
    document.body.style.overflow = '';
    toggle.setAttribute('aria-expanded', 'false');
  }
  if (toggle) toggle.addEventListener('click', openMenu);
  if (closeBtn) closeBtn.addEventListener('click', closeMenu);
  Array.prototype.forEach.call(document.querySelectorAll('.mobile-link'), function (link) {
    link.addEventListener('click', closeMenu);
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && !menu.classList.contains('hidden')) closeMenu();
  });

  /* ---------- Reveal по скроллу (IntersectionObserver) ---------- */
  var reveals = document.querySelectorAll('.reveal');
  if (reduceMotion || !('IntersectionObserver' in window)) {
    Array.prototype.forEach.call(reveals, function (el) { el.classList.add('is-visible'); });
  } else {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-visible');
          io.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -8% 0px' });
    Array.prototype.forEach.call(reveals, function (el) { io.observe(el); });
  }

  /* ---------- Лёгкий параллакс героя (только desktop, без reduce-motion) ---------- */
  var heroImg = document.getElementById('heroImg');
  if (heroImg && !reduceMotion && window.innerWidth > 768) {
    var ticking = false;
    window.addEventListener('scroll', function () {
      if (!ticking) {
        window.requestAnimationFrame(function () {
          var offset = window.scrollY;
          if (offset < window.innerHeight) {
            heroImg.style.transform = 'translateY(' + offset * 0.18 + 'px)';
          }
          ticking = false;
        });
        ticking = true;
      }
    }, { passive: true });
  }

  /* ---------- Грациозный фолбэк для изображений ---------- */
  Array.prototype.forEach.call(document.querySelectorAll('img'), function (img) {
    img.addEventListener('error', function () {
      // Контейнер уже имеет .img-shell (тёплый градиент) — просто прячем «битую» иконку
      img.style.opacity = '0';
    });
  });

  /* ---------- Дата брони: минимум — сегодня ---------- */
  var dateInput = document.getElementById('date');
  if (dateInput) {
    var today = new Date();
    var pad = function (n) { return String(n).padStart(2, '0'); };
    var iso = today.getFullYear() + '-' + pad(today.getMonth() + 1) + '-' + pad(today.getDate());
    dateInput.min = iso;
    dateInput.value = iso;
  }

  /* ---------- Валидация и отправка формы брони ---------- */
  var form = document.getElementById('reserveForm');
  var success = document.getElementById('reserveSuccess');
  var successMsg = document.getElementById('successMsg');
  var resetBtn = document.getElementById('reserveReset');

  function showError(field, show) {
    var err = field.parentElement.querySelector('.err');
    if (err) err.classList.toggle('hidden', !show);
    field.classList.toggle('border-red-400', show);
    field.classList.toggle('border-sand', !show);
  }

  if (form) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var name = document.getElementById('name');
      var phone = document.getElementById('phone');
      var guests = document.getElementById('guests');
      var date = document.getElementById('date');
      var time = document.getElementById('time');

      var ok = true;
      // Имя: минимум 2 символа
      var nameOk = name.value.trim().length >= 2;
      showError(name, !nameOk); if (!nameOk) ok = false;
      // Телефон: минимум 6 цифр
      var phoneDigits = phone.value.replace(/\D/g, '');
      var phoneOk = phoneDigits.length >= 6;
      showError(phone, !phoneOk); if (!phoneOk) ok = false;
      // Гости / дата / время
      var guestsOk = guests.value !== '';
      showError(guests, !guestsOk); if (!guestsOk) ok = false;
      var dateOk = date.value !== '';
      showError(date, !dateOk); if (!dateOk) ok = false;
      var timeOk = time.value !== '';
      showError(time, !timeOk); if (!timeOk) ok = false;

      if (!ok) {
        var firstErr = form.querySelector('.border-red-400');
        if (firstErr) firstErr.focus();
        return;
      }

      // Успех (на статике — демонстрация; здесь место для fetch() в CRM/бэкенд)
      if (successMsg) {
        successMsg.textContent = name.value.trim() + ', ваша бронь на ' + guests.value +
          ' гостя(ей) ' + date.value + ' в ' + time.value + ' принята. Мы свяжемся для подтверждения.';
      }
      form.classList.add('hidden');
      success.classList.remove('hidden');
    });
  }

  if (resetBtn) {
    resetBtn.addEventListener('click', function () {
      form.reset();
      if (dateInput) dateInput.value = dateInput.min;
      success.classList.add('hidden');
      form.classList.remove('hidden');
    });
  }
})();
