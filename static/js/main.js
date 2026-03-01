document.addEventListener('DOMContentLoaded', () => {
    console.log('Main JS Loaded');

    // Navbar scroll effect
    const navbar = document.querySelector('.navbar');
    window.addEventListener('scroll', () => {
        if (window.scrollY > 50) {
            navbar.classList.add('shadow', 'bg-white');
            navbar.classList.remove('bg-transparent');
        } else {
            navbar.classList.remove('shadow');
        }
    });

    // Lazy Loading Images
    const lazyImages = [].slice.call(document.querySelectorAll('img.lazy-load'));
    if ('IntersectionObserver' in window) {
        let lazyImageObserver = new IntersectionObserver((entries, observer) => {
            entries.forEach((entry) => {
                if (entry.isIntersecting) {
                    let lazyImage = entry.target;
                    lazyImage.src = lazyImage.dataset.src;
                    lazyImage.classList.remove('lazy-load');
                    lazyImage.classList.add('loaded');
                    lazyImageObserver.unobserve(lazyImage);
                }
            });
        });

        lazyImages.forEach((lazyImage) => {
            lazyImageObserver.observe(lazyImage);
        });
    } else {
        lazyImages.forEach((img) => {
            img.src = img.dataset.src;
            img.classList.add('loaded');
        });
    }

    // Auto-close alerts
    setTimeout(() => {
        document.querySelectorAll('.alert').forEach(alert => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        });
    }, 4000);
});
