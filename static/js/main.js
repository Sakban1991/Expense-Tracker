document.addEventListener('DOMContentLoaded', () => {
    const openModalBtn = document.getElementById('openModal');
    const closeModalBtn = document.getElementById('closeModal');
    const videoModal = document.getElementById('videoModal');
    const promoVideo = document.getElementById('promoVideo');
    const videoUrl = 'https://www.youtube.com/embed/dQw4w9WgXcQ'; // Placeholder video URL

    if (openModalBtn && videoModal && promoVideo) {
        openModalBtn.addEventListener('click', () => {
            promoVideo.src = videoUrl;
            videoModal.style.display = 'flex';
        });

        const closeModal = () => {
            videoModal.style.display = 'none';
            promoVideo.src = ''; // Stops the video from playing in background
        };

        if (closeModalBtn) {
            closeModalBtn.addEventListener('click', closeModal);
        }

        videoModal.addEventListener('click', (e) => {
            if (e.target === videoModal) {
                closeModal();
            }
        });

        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && videoModal.style.display === 'flex') {
                closeModal();
            }
        });
    }
});
