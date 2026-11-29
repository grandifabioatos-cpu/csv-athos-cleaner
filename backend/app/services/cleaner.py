import io
import pandas as pd
from typing import Dict, List, Optional

class CSVProcessor:
    MAX_FILE_SIZE = 10 * 1024 * 1024
    
    @staticmethod
    def validate_file(file_content: bytes, filename: str) -> Optional[str]:
        if not filename.lower().endswith('.csv'):
            return "Solo file CSV sono accettati"
        if len(file_content) > CSVProcessor.MAX_FILE_SIZE:
            return f"File troppo grande. Massimo {CSVProcessor.MAX_FILE_SIZE // (1024*1024)}MB."
        return None
    
    @staticmethod
    def process(file_content: bytes, rules: List[str]) -> Dict:
        try:
            # Decodifica sicura con fallback multipli
            text = None
            for enc in ['utf-8-sig', 'utf-8', 'latin-1', 'cp1252']:
                try:
                    text = file_content.decode(enc)
                    break
                except UnicodeDecodeError:
                    continue
            
            if text is None:
                return {"success": False, "error": "Impossibile decodificare il file"}
            
            # Parsing tollerante con engine python
            df = pd.read_csv(io.StringIO(text), sep=',', engine='python', on_bad_lines='skip')
            
            original_rows = len(df)
            stats = {"original_rows": original_rows, "original_cols": len(df.columns)}
            
            # Pulizia header
            df.columns = df.columns.str.strip()
            
            if "remove_duplicates" in rules:
                before = len(df)
                df = df.drop_duplicates()
                stats["duplicates_removed"] = before - len(df)
                
            if "strip_spaces" in rules:
                text_cols = df.select_dtypes(include=['object']).columns
                for col in text_cols:
                    df[col] = df[col].astype(str).str.strip()
                stats["spaces_cleaned"] = len(text_cols)
                
            if "fix_dates" in rules:
                date_cols_fixed = 0
                for col in df.columns:
                    if any(kw in col.lower() for kw in ['date', 'data', 'tempo']):
                        try:
                            # dayfirst=True gestisce DD/MM/YYYY correttamente
                            parsed = pd.to_datetime(df[col], errors='coerce', dayfirst=True)
                            valid_count = parsed.notna().sum()
                            if valid_count > 0:
                                df[col] = parsed.dt.strftime('%Y-%m-%d')
                                date_cols_fixed += 1
                        except Exception:
                            pass
                stats["dates_formatted"] = date_cols_fixed
            
            stats["final_rows"] = len(df)
            
            csv_buffer = io.StringIO()
            df.to_csv(csv_buffer, index=False)
            csv_buffer.seek(0)
            
            preview = df.head(5).to_dict(orient='records')
            
            return {
                "success": True,
                "data": csv_buffer.getvalue(),
                "stats": stats,
                "preview": preview
            }
            
        except Exception as e:
            # Mai lasciare che un'eccezione non gestita crashi il server
            return {"success": False, "error": str(e)}
