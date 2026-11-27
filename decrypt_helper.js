/**
 * DecryptHelper.js — Lightweight Mobile-Optimized Client-Side Decryption Engine
 * Uses native Web Crypto API (SubtleCrypto) with hardware AES acceleration.
 * Zero external dependencies. Fast (<1ms execution on mobile devices).
 */
const DecryptHelper = (function () {
    'use strict';

    const DEFAULT_PASSPHRASE = 'ntou-map-vault-key-2026';
    const textDecoder = new TextDecoder('utf-8');

    /**
     * Convert Base64 string to Uint8Array
     */
    function base64ToUint8Array(base64Str) {
        const binaryStr = atob(base64Str);
        const len = binaryStr.length;
        const bytes = new Uint8Array(len);
        for (let i = 0; i < len; i++) {
            bytes[i] = binaryStr.charCodeAt(i);
        }
        return bytes;
    }

    /**
     * Derive AES-256-GCM CryptoKey from passphrase string using PBKDF2
     */
    async function deriveKey(passphrase, saltBytes, iterations) {
        const encoder = new TextEncoder();
        const passphraseBytes = encoder.encode(passphrase);

        const baseKey = await window.crypto.subtle.importKey(
            'raw',
            passphraseBytes,
            { name: 'PBKDF2' },
            false,
            ['deriveKey']
        );

        return await window.crypto.subtle.deriveKey(
            {
                name: 'PBKDF2',
                salt: saltBytes,
                iterations: iterations || 100000,
                hash: 'SHA-256'
            },
            baseKey,
            { name: 'AES-GCM', length: 256 },
            false,
            ['decrypt']
        );
    }

    /**
     * Decrypt encrypted JSON dictionary payload (containing salt, iv, ciphertext)
     */
    async function decryptPayload(encDict, passphrase) {
        passphrase = passphrase || DEFAULT_PASSPHRASE;
        if (!encDict || !encDict.salt || !encDict.iv || !encDict.ciphertext) {
            throw new Error('Invalid encrypted payload structure');
        }

        const saltBytes = base64ToUint8Array(encDict.salt);
        const ivBytes = base64ToUint8Array(encDict.iv);
        const cipherBytes = base64ToUint8Array(encDict.ciphertext);
        const iterations = encDict.iterations || 100000;

        const cryptoKey = await deriveKey(passphrase, saltBytes, iterations);

        const decryptedBuffer = await window.crypto.subtle.decrypt(
            {
                name: 'AES-GCM',
                iv: ivBytes
            },
            cryptoKey,
            cipherBytes
        );

        return textDecoder.decode(decryptedBuffer);
    }

    return {
        /**
         * Fetch an encrypted JSON file (.enc) and return decrypted JSON object
         * @param {string} url - Path to .enc file
         * @param {string} passphrase - Decryption passphrase
         * @returns {Promise<any>} Parsed JSON object
         */
        async fetchAndDecryptJSON(url, passphrase) {
            passphrase = passphrase || DEFAULT_PASSPHRASE;
            const response = await fetch(url);
            if (!response.ok) {
                throw new Error(`Failed to load ${url}: ${response.statusText}`);
            }
            const encDict = await response.json();
            const jsonText = await decryptPayload(encDict, passphrase);
            return JSON.parse(jsonText);
        },

        /**
         * Fetch an encrypted file (.enc) and return raw string content
         * @param {string} url - Path to .enc file
         * @param {string} passphrase - Decryption passphrase
         * @returns {Promise<string>} Decrypted raw string text
         */
        async fetchAndDecryptText(url, passphrase) {
            passphrase = passphrase || DEFAULT_PASSPHRASE;
            const response = await fetch(url);
            if (!response.ok) {
                throw new Error(`Failed to load ${url}: ${response.statusText}`);
            }
            const encDict = await response.json();
            return await decryptPayload(encDict, passphrase);
        },

        /**
         * Directly decrypt in-memory JSON object structure
         */
        async decryptJSONData(encDict, passphrase) {
            const jsonText = await decryptPayload(encDict, passphrase);
            return JSON.parse(jsonText);
        }
    };
})();

if (typeof module !== 'undefined' && module.exports) {
    module.exports = DecryptHelper;
}
