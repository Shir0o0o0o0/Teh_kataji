/**
 * Teh Kataji — Progressive Vanilla JS
 * - Mobile App-Shell sidebar drawer
 * - Flash alert dismissal
 * - AJAX Add-to-Cart with CSRF & live badge/toast
 * - Product detail thumbnail gallery switcher
 * - Admin Dashboard bar heights & SVG Donut chart
 * - Admin Edit Produk modal dialog & delete-mode toggle
 */

(function () {
    'use strict';

    /* 1. Mobile Sidebar Drawer */
    function initSidebarDrawer() {
        const sidebar = document.getElementById('app-sidebar');
        const trigger = document.getElementById('mobile-menu-trigger');
        const closeBtn = document.getElementById('sidebar-close-btn');
        const backdrop = document.getElementById('sidebar-backdrop');
        if (!sidebar || !trigger) return;

        function setOpen(open) {
            sidebar.classList.toggle('is-open', open);
            trigger.setAttribute('aria-expanded', open ? 'true' : 'false');
            if (backdrop) backdrop.hidden = !open;
        }

        trigger.addEventListener('click', () => setOpen(true));
        if (closeBtn) closeBtn.addEventListener('click', () => setOpen(false));
        if (backdrop) backdrop.addEventListener('click', () => setOpen(false));

        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && sidebar.classList.contains('is-open')) {
                setOpen(false);
                trigger.focus();
            }
        });
    }

    /* 2. Dismissible Flash Alerts */
    function initAlerts() {
        document.querySelectorAll('[data-dismiss-alert]').forEach((btn) => {
            btn.addEventListener('click', () => {
                const box = btn.closest('.flash-alert');
                if (box) box.remove();
            });
        });
    }

    /* 3. Progressive Async Add-to-Cart */
    function initCartForms() {
        const forms = document.querySelectorAll('form[data-add-to-cart]');
        const toast = document.getElementById('cart-toast');
        const badges = document.querySelectorAll('[data-cart-count]');
        let toastTimer = null;

        function showToast(message) {
            if (!toast) return;
            toast.textContent = message;
            toast.hidden = false;
            clearTimeout(toastTimer);
            toastTimer = setTimeout(() => {
                toast.hidden = true;
            }, 3200);
        }

        forms.forEach((form) => {
            form.addEventListener('submit', async (event) => {
                event.preventDefault();
                const btn = form.querySelector('button[type="submit"]');
                const prevText = btn ? btn.textContent : '';
                if (btn) btn.disabled = true;

                try {
                    const response = await fetch(form.action, {
                        method: 'POST',
                        headers: { 'X-Requested-With': 'XMLHttpRequest' },
                        body: new FormData(form),
                    });

                    if (!response.ok) {
                        form.submit();
                        return;
                    }

                    const data = await response.json();
                    if (data.ok) {
                        badges.forEach((el) => {
                            el.textContent = data.cart_count;
                        });
                        showToast(`${data.tea_name} ditambahkan ke keranjang.`);
                    }
                } catch (_) {
                    form.submit();
                    return;
                } finally {
                    if (btn) {
                        btn.disabled = false;
                        if (prevText.trim()) btn.textContent = prevText;
                    }
                }
            });
        });
    }

    /* 4. Product Detail Thumbnail Switcher */
    function initProductGallery() {
        const mainImg = document.getElementById('detail-main-image');
        const thumbs = document.querySelectorAll('[data-gallery-thumb]');
        if (!mainImg || !thumbs.length) return;

        thumbs.forEach((thumb) => {
            thumb.addEventListener('click', () => {
                mainImg.src = thumb.dataset.galleryThumb;
                thumbs.forEach((t) => t.classList.toggle('is-active', t === thumb));
            });
        });
    }

    /* 5. Admin Dashboard Charts (Bars & SVG Donut) */
    function initDashboardCharts() {
        document.querySelectorAll('.bar-chart__fill[data-bar-height]').forEach((bar) => {
            bar.style.blockSize = `${bar.dataset.barHeight}%`;
        });

        document.querySelectorAll('.donut-legend__dot[data-dot-color]').forEach((dot) => {
            dot.style.backgroundColor = dot.dataset.dotColor;
        });

        const dataScript = document.getElementById('donut-segments-data');
        const group = document.getElementById('donut-segments-group');
        if (!dataScript || !group) return;

        let segments = [];
        try {
            segments = JSON.parse(dataScript.textContent);
        } catch (_) {
            return;
        }

        const radius = 56;
        const circumference = 2 * Math.PI * radius;
        let accumulated = 0;

        segments.forEach((seg, index) => {
            const pct = Math.max(0, Number(seg.share) || 0);
            const dash = (pct / 100) * circumference;
            const circle = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
            circle.setAttribute('cx', '80');
            circle.setAttribute('cy', '80');
            circle.setAttribute('r', String(radius));
            circle.setAttribute('fill', 'none');
            circle.setAttribute('stroke', index === 0 ? 'url(#oliveDonutGrad)' : seg.color);
            circle.setAttribute('stroke-width', '24');
            circle.setAttribute('stroke-dasharray', `${dash} ${circumference}`);
            circle.setAttribute('stroke-dashoffset', String(-accumulated));
            circle.setAttribute('transform', 'rotate(-90 80 80)');
            group.appendChild(circle);
            accumulated += dash;
        });
    }

    /* 6. Admin Edit Produk Modal & Delete Mode */
    function initAdminProducts() {
        const dialog = document.getElementById('product-modal');
        const addBtn = document.getElementById('open-add-product');
        const closeBtn = document.getElementById('close-product-modal');
        const cancelBtn = document.getElementById('cancel-product-modal');
        const titleEl = document.getElementById('product-modal-title');
        const actionEl = document.getElementById('modal-action');
        const idEl = document.getElementById('modal-product-id');
        const nameEl = document.getElementById('modal-name');
        const catEl = document.getElementById('modal-category');
        const priceEl = document.getElementById('modal-price');
        const costEl = document.getElementById('modal-cost');
        const stockEl = document.getElementById('modal-stock');
        const weightEl = document.getElementById('modal-weight');
        const originEl = document.getElementById('modal-origin');
        const imgPathEl = document.getElementById('modal-image-path');
        const notesEl = document.getElementById('modal-notes');
        const descEl = document.getElementById('modal-description');

        if (dialog && addBtn) {
            addBtn.addEventListener('click', () => {
                titleEl.textContent = 'Tambah Produk Teh';
                actionEl.value = 'create';
                idEl.value = '';
                nameEl.value = '';
                catEl.value = 'warm';
                priceEl.value = '145000';
                costEl.value = '65000';
                stockEl.value = '40';
                weightEl.value = '75g Loose Leaf Tin';
                originEl.value = 'West Java · 1,450m';
                imgPathEl.selectedIndex = 0;
                notesEl.value = '';
                descEl.value = '';
                dialog.showModal();
            });

            document.querySelectorAll('[data-edit-product]').forEach((btn) => {
                btn.addEventListener('click', () => {
                    titleEl.textContent = `Edit ${btn.dataset.name}`;
                    actionEl.value = 'update';
                    idEl.value = btn.dataset.id;
                    nameEl.value = btn.dataset.name;
                    catEl.value = btn.dataset.category;
                    priceEl.value = btn.dataset.price;
                    costEl.value = btn.dataset.costPrice;
                    stockEl.value = btn.dataset.stock;
                    weightEl.value = btn.dataset.weight;
                    originEl.value = btn.dataset.origin;
                    if (btn.dataset.imagePath) imgPathEl.value = btn.dataset.imagePath;
                    notesEl.value = btn.dataset.tastingNotes || '';
                    descEl.value = btn.dataset.description || '';
                    dialog.showModal();
                });
            });

            if (closeBtn) closeBtn.addEventListener('click', () => dialog.close());
            if (cancelBtn) cancelBtn.addEventListener('click', () => dialog.close());
        }

        const deleteToggle = document.getElementById('toggle-delete-mode');
        if (deleteToggle) {
            deleteToggle.addEventListener('click', () => {
                const pressed = deleteToggle.getAttribute('aria-pressed') === 'true';
                const next = !pressed;
                deleteToggle.setAttribute('aria-pressed', next ? 'true' : 'false');
                document.querySelectorAll('.admin-delete-form').forEach((f) => {
                    f.hidden = !next;
                });
            });
        }
    }

    document.addEventListener('DOMContentLoaded', () => {
        initSidebarDrawer();
        initAlerts();
        initCartForms();
        initProductGallery();
        initDashboardCharts();
        initAdminProducts();
    });
})();
