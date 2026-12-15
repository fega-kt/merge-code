# Port FE core (giai đoạn 2)

- STT 53 (8d5eb21901): `src/components/TinyMCE.tsx` toolbar: `tools.length > 0 && (!isMobile || (Array.isArray(toolbar) && toolbar?.length)) ? tools.join(' | ') : false`; `tinymce.module.scss` thêm media query 768px (.tox-toolbar--scrolling wrap) trong khối :global. Không cờ. Giữ maxSize/paperSize.
- e67a9d3fca: `attachment/modals/preview/Preview.tsx` (FilePreview): khi cờ PREVIEW_UNSUPPORTED_WARNING_ENABLED bật, bọc `await getPreviewUrl` try/catch (setHasError, message.warning t('common-message-preview-unsupported'), onLoad, return); `if (hasError) return null`. Cờ tắt giữ hành vi cũ (lỗi vẫn throw). Doji dùng finally onLoad + component UnsupportedPreview; v3.0.1 đã có blockUnsupportedPreview theo extension nên chỉ thêm nhánh lỗi.
- Chưa build/tsc (không có node_modules); không commit.
