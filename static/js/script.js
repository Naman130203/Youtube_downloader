// Wait for the DOM to load
    document.addEventListener('DOMContentLoaded', () => {
        // Get form and elements
        const urlForm = document.getElementById('url-form');
        const urlInput = document.getElementById('url-input');
        const loading = document.getElementById('loading');
        const videoInfo = document.getElementById('video-info');
        const videoTitle = document.getElementById('video-title');
        const formatSelect = document.getElementById('format-select');
        const downloadForm = document.getElementById('download-form');
        const downloadUrl = document.getElementById('download-url');
        const errorMessage = document.getElementById('error-message');

        // Handle URL form submission
        urlForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const url = urlInput.value.trim();

            loading.classList.remove('d-none');
            videoInfo.classList.add('d-none');
            errorMessage.classList.add('d-none');

            try {
                const response = await fetch('/get_formats', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
                    body: new URLSearchParams({ 'url': url })
                });
                const data = await response.json();
                console.log('Response from /get_formats:', data);

                if (response.ok && data.formats && data.formats.length > 0) {
                    videoTitle.textContent = data.title || 'Unknown Video';
                    downloadUrl.value = url;
                    formatSelect.innerHTML = '<option value="" disabled selected>Choose a quality 📹</option>';

                    data.formats.forEach(format => {
                        const option = document.createElement('option');
                        option.value = format.format_id;
                        option.textContent = `${format.resolution || 'Unknown'}p`;
                        formatSelect.appendChild(option);
                    });

                    videoInfo.classList.remove('d-none');
                    loading.classList.add('d-none');
                } else {
                    errorMessage.textContent = data.error || 'No formats found or server error! Try again? 😿';
                    errorMessage.classList.remove('d-none');
                    loading.classList.add('d-none');
                }
            } catch (err) {
                console.error('Error in fetch:', err);
                errorMessage.textContent = 'Oops! Network issue or invalid response, try again! 😺';
                errorMessage.classList.remove('d-none');
                loading.classList.add('d-none');
            }
        });

        // Handle download form submission
        downloadForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            loading.classList.remove('d-none');
            videoInfo.classList.add('d-none');
            errorMessage.classList.add('d-none');

            try {
                const formData = new FormData(downloadForm);
                const response = await fetch('/download', {
                    method: 'POST',
                    body: formData
                });

                if (response.ok) {
                    const blob = await response.blob();
                    const url = window.URL.createObjectURL(blob);
                    const a = document.createElement('a');
                    a.href = url;
                    a.download = 'video.mp4';
                    document.body.appendChild(a);
                    a.click();
                    document.body.removeChild(a);
                    window.URL.revokeObjectURL(url);
                    loading.classList.add('d-none');
                    alert('Video downloaded! Enjoy! 🎉');
                } else {
                    const data = await response.json();
                    errorMessage.textContent = data.error || 'Download failed! Try again? 😿';
                    errorMessage.classList.remove('d-none');
                    loading.classList.add('d-none');
                }
            } catch (err) {
                console.error('Error in download:', err);
                errorMessage.textContent = 'Oops! Download issue, try again! 😺';
                errorMessage.classList.remove('d-none');
                loading.classList.add('d-none');
            }
        });
    });