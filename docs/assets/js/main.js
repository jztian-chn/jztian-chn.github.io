(function () {
  "use strict";

  const navLinks = document.getElementById("nav-links");
  const menuToggle = document.getElementById("menu-toggle");

  // -------------------------------------------------------------------------
  // Mobile Navigation Menu
  // -------------------------------------------------------------------------
  if (menuToggle && navLinks) {
    menuToggle.addEventListener("click", () => {
      const open = navLinks.classList.toggle("open");
      menuToggle.setAttribute("aria-expanded", String(open));
    });

    navLinks.querySelectorAll("a").forEach((link) => {
      link.addEventListener("click", () => {
        navLinks.classList.remove("open");
        menuToggle.setAttribute("aria-expanded", "false");
      });
    });
  }

  // -------------------------------------------------------------------------
  // Clipboard Helper
  // -------------------------------------------------------------------------
  async function copyText(text, btn) {
    if (!text) return;
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        await navigator.clipboard.writeText(text);
      } else {
        const ta = document.createElement("textarea");
        ta.value = text;
        ta.style.position = "fixed";
        ta.style.opacity = "0";
        document.body.appendChild(ta);
        ta.select();
        document.execCommand("copy");
        document.body.removeChild(ta);
      }
      if (btn) {
        const prevText = btn.textContent;
        btn.classList.add("copied");
        btn.textContent = prevText.startsWith("[") ? "[copied]" : "Copied";
        window.setTimeout(() => {
          btn.classList.remove("copied");
          btn.textContent = prevText;
        }, 1600);
      }
    } catch (_) {
      // Clipboard failed silently
    }
  }

  document.querySelectorAll("[data-copy-text]").forEach((btn) => {
    btn.addEventListener("click", () => {
      copyText(btn.getAttribute("data-copy-text"), btn);
    });
  });

  // -------------------------------------------------------------------------
  // Print Button
  // -------------------------------------------------------------------------
  const printBtn = document.getElementById("print-btn");
  if (printBtn) {
    printBtn.addEventListener("click", () => window.print());
  }

  // -------------------------------------------------------------------------
  // Publication Filtering by Research Direction & BibTeX Toggles
  // -------------------------------------------------------------------------
  const filterButtons = document.querySelectorAll(".filter-btn[data-filter]");
  const pubItems = document.querySelectorAll(".pub-item");
  const pubCountEl = document.getElementById("pub-visible-count");
  const pubSection = document.getElementById("publications");

  // Compute accurate counts dynamically from data-tags
  document.querySelectorAll("[data-count-for]").forEach((el) => {
    const key = el.getAttribute("data-count-for");
    if (key === "all") {
      el.textContent = String(pubItems.length);
      return;
    }
    let n = 0;
    pubItems.forEach((item) => {
      const tags = (item.getAttribute("data-tags") || "").split(/\s+/);
      if (tags.includes(key)) n += 1;
    });
    el.textContent = String(n);
  });

  function applyFilter(filter) {
    let visible = 0;
    pubItems.forEach((item) => {
      const tags = (item.getAttribute("data-tags") || "").split(/\s+/);
      const show = filter === "all" || tags.includes(filter);
      item.classList.toggle("hidden", !show);
      if (show) visible += 1;
    });
    filterButtons.forEach((b) => {
      b.classList.toggle("active", b.getAttribute("data-filter") === filter);
    });
    if (pubCountEl) {
      pubCountEl.textContent = String(visible);
    }
  }

  filterButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
      applyFilter(btn.getAttribute("data-filter"));
    });
  });

  // Clicking research tags in Bio / Research section jumps to Publications & filters
  document.querySelectorAll("[data-jump-filter]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const targetFilter = btn.getAttribute("data-jump-filter");
      applyFilter(targetFilter);
      if (pubSection) {
        pubSection.scrollIntoView({ behavior: "smooth", block: "start" });
      }
    });
  });

  // Clicking a research tag badge directly under a publication filters by that tag
  document.querySelectorAll("[data-filter-trigger]").forEach((btn) => {
    btn.addEventListener("click", () => {
      applyFilter(btn.getAttribute("data-filter-trigger"));
    });
  });

  document.querySelectorAll(".bib-toggle").forEach((btn) => {
    btn.addEventListener("click", () => {
      const item = btn.closest(".pub-item");
      const box = item ? item.querySelector(".bib-box") : null;
      if (!box) return;
      const isHidden = box.hasAttribute("hidden");
      if (isHidden) {
        box.removeAttribute("hidden");
        btn.setAttribute("aria-expanded", "true");
      } else {
        box.setAttribute("hidden", "");
        btn.setAttribute("aria-expanded", "false");
      }
    });
  });

  document.querySelectorAll(".bib-copy").forEach((btn) => {
    btn.addEventListener("click", () => {
      const item = btn.closest(".pub-item");
      const box = item ? item.querySelector(".bib-box") : null;
      if (box) {
        copyText(box.textContent.trim(), btn);
      }
    });
  });

  // -------------------------------------------------------------------------
  // Scroll-spy for Navigation Links
  // -------------------------------------------------------------------------
  const sections = document.querySelectorAll("main section[id]");
  const navAnchors = document.querySelectorAll('.nav-links a[href^="#"]');

  if ("IntersectionObserver" in window && sections.length && navAnchors.length) {
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          const id = entry.target.getAttribute("id");
          navAnchors.forEach((a) => {
            a.classList.toggle("active", a.getAttribute("href") === "#" + id);
          });
        });
      },
      { rootMargin: "-25% 0px -65% 0px" }
    );
    sections.forEach((sec) => observer.observe(sec));
  }
})();
