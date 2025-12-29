/**
 * Play audio from a Blob
 */
export async function playAudioBlob(audioBlob: Blob): Promise<void> {  
    return new Promise((resolve, reject) => {
        // Create temporary URL for the blob
        const audioUrl = URL.createObjectURL(audioBlob);
        const audio = new Audio(audioUrl);

        audio.onended = () => {
            // Clean up: revoke the URL to free memory
            URL.revokeObjectURL(audioUrl);
            resolve();
        };

        audio.onerror = (error) => {
            // Clean up on error as well
            URL.revokeObjectURL(audioUrl);
            reject(error);
        };

        // Start playback
        audio.play().catch(reject);
    });
}

/**
 * Convert audio Blob to base64 (for debugging/logging)
 */

export async function blobToBase64(blob: Blob): Promise<string> {
    return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onloadend = () => resolve(reader.result as string);
    reader.onerror = reject;
    reader.readAsDataURL(blob);
  });
}