
## ContentOption2.tsx (HomeContentOption2Legacy) - bug 111386
- Port theo Doji 3202c7831e: bo handleClick + useEffect + id={item?.NAVIGATE}; them onClick={() => window.open(item.NAVIGATE, '_self')} tren div card; doi import React (bo useCallback/useEffect khong dung).
- Khong port allowManageSignature (ImportExcelUserModal). Khong build/commit.
