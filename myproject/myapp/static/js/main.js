/**
 * PatientCare MRCMS – main.js  (Phase 2)
 * Custom JavaScript: counters, sidebar, smooth scroll, flash auto-dismiss.
 */

document.addEventListener('DOMContentLoaded', function () {

  /* ── 1. Auto-dismiss flash messages ── */
  document.querySelectorAll('#flash-messages .alert').forEach(function (el) {
    setTimeout(function () {
      const a = bootstrap.Alert.getOrCreateInstance(el);
      a.close();
    }, 4500);
  });

  /* ── 2. Smooth scroll for in-page anchors ── */
  document.querySelectorAll('a[href^="#"]').forEach(function (anchor) {
    anchor.addEventListener('click', function (e) {
      const target = document.querySelector(this.getAttribute('href'));
      if (target) {
        e.preventDefault();
        target.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
    });
  });

  /* ── 3. Animated counter (homepage stats) ── */
  function animateCounter(el) {
    const target = parseInt(el.getAttribute('data-target'), 10);
    const duration = 1800;
    const step = target / (duration / 16);
    let current = 0;

    const timer = setInterval(function () {
      current += step;
      if (current >= target) {
        current = target;
        clearInterval(timer);
      }
      el.textContent = Math.floor(current).toLocaleString() + '+';
    }, 16);
  }

  const counterObserver = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (entry.isIntersecting) {
        animateCounter(entry.target);
        counterObserver.unobserve(entry.target);
      }
    });
  }, { threshold: 0.4 });

  document.querySelectorAll('.counter').forEach(function (el) {
    counterObserver.observe(el);
  });

  /* ── 4. Active nav link highlight ── */
  const currentPath = window.location.pathname;
  document.querySelectorAll('.pc-navbar .nav-link').forEach(function (link) {
    if (link.getAttribute('href') === currentPath) {
      link.classList.add('active');
    }
  });

  /* ── 5. Scroll-to-top button (appears after 300px scroll) ── */
  const scrollBtn = document.createElement('button');
  scrollBtn.innerHTML = '<i class="bi bi-arrow-up"></i>';
  scrollBtn.setAttribute('aria-label', 'Scroll to top');
  Object.assign(scrollBtn.style, {
    position: 'fixed', bottom: '24px', right: '24px',
    width: '44px', height: '44px', borderRadius: '50%',
    background: 'var(--pc-primary)', color: '#fff', border: 'none',
    boxShadow: '0 4px 16px rgba(21,101,192,.4)', cursor: 'pointer',
    display: 'none', alignItems: 'center', justifyContent: 'center',
    fontSize: '1.1rem', zIndex: '500', transition: 'opacity .2s',
  });
  document.body.appendChild(scrollBtn);

  window.addEventListener('scroll', function () {
    scrollBtn.style.display = window.scrollY > 300 ? 'flex' : 'none';
  });
  scrollBtn.addEventListener('click', function () {
    window.scrollTo({ top: 0, behavior: 'smooth' });
  });

  /* ── 6. Navbar shrink on scroll ── */
  const navbar = document.querySelector('.pc-navbar');
  if (navbar) {
    window.addEventListener('scroll', function () {
      if (window.scrollY > 60) {
        navbar.style.padding = '5px 0';
      } else {
        navbar.style.padding = '10px 0';
      }
    });
  }

  /* ── 7. Animate cards on scroll into view ── */
  const fadeObserver = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (entry.isIntersecting) {
        entry.target.style.opacity = '1';
        entry.target.style.transform = 'translateY(0)';
        fadeObserver.unobserve(entry.target);
      }
    });
  }, { threshold: 0.1 });

  document.querySelectorAll('.feature-card, .value-card, .team-card, .stat-card, .contact-info-card').forEach(function (card) {
    card.style.opacity = '0';
    card.style.transform = 'translateY(20px)';
    card.style.transition = 'opacity .4s ease, transform .4s ease';
    fadeObserver.observe(card);
  });

});
