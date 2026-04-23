"""
SCREENER BASE CLASS
====================

Classe padre condivisa per:
- Stocks Screener (AZIONI)
- Funds Screener (FONDI) - Maggio 2026
- ETF Screener (ETF) - Maggio 2026

Fornisce funzionalità comuni:
- Data fetching (Yahoo Finance)
- Filtering logic
- Results formatting
- Reporting
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime
import logging
import pandas as pd
import yfinance as yf

logger = logging.getLogger(__name__)

# ============================================================================
# DATA CLASSES
# ============================================================================

@dataclass
class ScreenerResult:
    """Result di uno screening"""
    ticker: str
    name: str
    section: str  # 'stocks', 'funds', 'etfs'
    score: float
    metrics: Dict[str, Any]
    filters_passed: List[str]
    filters_failed: List[str]
    timestamp: datetime = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()

@dataclass
class ScreenerConfig:
    """Configurazione screener"""
    markets: List[str]
    filters: Dict[str, Any]
    max_results: int = 50
    min_data_quality: float = 0.7  # Min 70% dati disponibili
    cache_ttl: int = 3600  # Cache 1 ora

# ============================================================================
# BASE SCREENER CLASS
# ============================================================================

class BaseScreener(ABC):
    """
    Classe astratta per screener.
    
    Subclassare per implementare:
    - StockScreener (AZIONI)
    - FundScreener (FONDI)
    - ETFScreener (ETF)
    """
    
    def __init__(self, config: ScreenerConfig):
        """
        Inizializza screener
        
        Args:
            config: ScreenerConfig con parametri
        """
        self.config = config
        self.results: List[ScreenerResult] = []
        self.errors: List[Dict[str, str]] = []
        self.logger = logger
        
    # =====================================================================
    # ABSTRACT METHODS (implementare in subclass)
    # =====================================================================
    
    @abstractmethod
    def fetch_data(self, ticker: str) -> Optional[Dict[str, Any]]:
        """
        Scarica dati per un ticker
        
        Implementare in subclass:
        - Stocks: P/B, ROE, EV/FCF, Debt
        - Funds: TER, Alpha, Sharpe, Perf, Vol, Draw
        - ETF: TER, Tracking, AUM, Spread, Replica, Age
        """
        pass
    
    @abstractmethod
    def apply_filters(self, data: Dict[str, Any]) -> tuple[bool, List[str], List[str]]:
        """
        Applica filtri ai dati
        
        Return:
            (passed: bool, filters_passed: List, filters_failed: List)
        
        Implementare in subclass con logica specifica per sezione
        """
        pass
    
    @abstractmethod
    def calculate_score(self, data: Dict[str, Any]) -> float:
        """
        Calcola score per il risultato (0-100)
        
        Implementare in subclass con formula specifica
        """
        pass
    
    # =====================================================================
    # COMMON METHODS (usare in subclass)
    # =====================================================================
    
    def screen(self, tickers: List[str]) -> List[ScreenerResult]:
        """
        Esegui screening su lista di ticker
        
        Args:
            tickers: Lista di ticker da screennare
            
        Return:
            Lista di risultati positivi
        """
        self.logger.info(f"Starting screening on {len(tickers)} tickers")
        self.results = []
        self.errors = []
        
        for i, ticker in enumerate(tickers, 1):
            try:
                # Log progress
                if i % 100 == 0:
                    self.logger.info(f"Progress: {i}/{len(tickers)}")
                
                # Fetch data
                data = self.fetch_data(ticker)
                if data is None:
                    continue
                
                # Apply filters
                passed, filters_passed, filters_failed = self.apply_filters(data)
                
                if not passed:
                    continue
                
                # Calculate score
                score = self.calculate_score(data)
                
                # Create result
                result = ScreenerResult(
                    ticker=ticker,
                    name=data.get('name', 'N/A'),
                    section=self.__class__.__name__.replace('Screener', '').lower(),
                    score=score,
                    metrics=data,
                    filters_passed=filters_passed,
                    filters_failed=filters_failed
                )
                
                self.results.append(result)
                
            except Exception as e:
                self.logger.warning(f"Error screening {ticker}: {str(e)}")
                self.errors.append({
                    'ticker': ticker,
                    'error': str(e)
                })
        
        # Sort by score
        self.results.sort(key=lambda x: x.score, reverse=True)
        
        # Limit results
        self.results = self.results[:self.config.max_results]
        
        self.logger.info(f"Screening complete: {len(self.results)} results")
        
        return self.results
    
    def get_results(self) -> List[ScreenerResult]:
        """Ritorna risultati attuali"""
        return self.results
    
    def get_errors(self) -> List[Dict[str, str]]:
        """Ritorna errori durante screening"""
        return self.errors
    
    def to_dataframe(self) -> pd.DataFrame:
        """Converti risultati a pandas DataFrame"""
        data = []
        for result in self.results:
            row = {
                'Ticker': result.ticker,
                'Name': result.name,
                'Score': result.score,
            }
            # Aggiungi metrics
            row.update(result.metrics)
            data.append(row)
        
        return pd.DataFrame(data)
    
    def to_dict(self) -> List[Dict[str, Any]]:
        """Converti risultati a dict per JSON"""
        return [
            {
                'ticker': r.ticker,
                'name': r.name,
                'score': r.score,
                'metrics': r.metrics,
                'filters_passed': r.filters_passed,
                'filters_failed': r.filters_failed,
                'timestamp': r.timestamp.isoformat()
            }
            for r in self.results
        ]
    
    def export_excel(self, filename: str) -> bool:
        """Esporta risultati a Excel"""
        try:
            df = self.to_dataframe()
            df.to_excel(filename, index=False)
            self.logger.info(f"Results exported to {filename}")
            return True
        except Exception as e:
            self.logger.error(f"Error exporting to Excel: {str(e)}")
            return False
    
    def export_csv(self, filename: str) -> bool:
        """Esporta risultati a CSV"""
        try:
            df = self.to_dataframe()
            df.to_csv(filename, index=False)
            self.logger.info(f"Results exported to {filename}")
            return True
        except Exception as e:
            self.logger.error(f"Error exporting to CSV: {str(e)}")
            return False
    
    # =====================================================================
    # STATISTICS
    # =====================================================================
    
    def get_stats(self) -> Dict[str, Any]:
        """Ritorna statistiche screening"""
        return {
            'total_results': len(self.results),
            'total_errors': len(self.errors),
            'average_score': sum(r.score for r in self.results) / len(self.results) if self.results else 0,
            'min_score': min(r.score for r in self.results) if self.results else 0,
            'max_score': max(r.score for r in self.results) if self.results else 0,
            'error_rate': len(self.errors) / (len(self.results) + len(self.errors)) if self.results or self.errors else 0
        }
    
    # =====================================================================
    # LOGGING
    # =====================================================================
    
    def log_summary(self):
        """Log summary dei risultati"""
        stats = self.get_stats()
        self.logger.info("=" * 80)
        self.logger.info(f"SCREENING SUMMARY - {self.__class__.__name__}")
        self.logger.info("=" * 80)
        self.logger.info(f"Total Results: {stats['total_results']}")
        self.logger.info(f"Total Errors: {stats['total_errors']}")
        self.logger.info(f"Average Score: {stats['average_score']:.2f}")
        self.logger.info(f"Min Score: {stats['min_score']:.2f}")
        self.logger.info(f"Max Score: {stats['max_score']:.2f}")
        self.logger.info(f"Error Rate: {stats['error_rate']*100:.2f}%")
        self.logger.info("=" * 80)

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def fetch_yahoo_data(ticker: str, timeout: int = 10) -> Optional[Dict[str, Any]]:
    """
    Utility function per fetchare dati da Yahoo Finance
    
    Args:
        ticker: Ticker symbol
        timeout: Timeout in secondi
        
    Return:
        Dict con dati o None se errore
    """
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        
        if not info:
            return None
        
        return {
            'ticker': ticker,
            'name': info.get('longName', 'N/A'),
            'currency': info.get('currency', 'EUR'),
            'market_cap': info.get('marketCap', 0),
            'price': info.get('currentPrice', 0),
            'info': info
        }
    
    except Exception as e:
        logger.warning(f"Error fetching {ticker}: {str(e)}")
        return None

def validate_data_quality(data: Dict[str, Any], required_fields: List[str]) -> float:
    """
    Valida qualità dei dati
    
    Args:
        data: Dict con dati
        required_fields: List di campi richiesti
        
    Return:
        Score 0-1 di qualità dei dati
    """
    if not data:
        return 0.0
    
    available = sum(1 for field in required_fields if data.get(field) is not None)
    return available / len(required_fields) if required_fields else 0.0
