
"use client";

import { useState, useCallback, useEffect } from "react";
import Link from "next/link";
import {
  ArrowDown,
  CheckCircle2,
  ChevronDown,
  HelpCircle,
  Loader2,
  MoreVertical,
  UserCircle,
} from "lucide-react";
import {
  useTonAddress,
  useTonConnectUI,
  useTonWallet,
} from '@tonconnect/ui-react';
import { Address, toNano, JettonMaster, TonClient } from '@ton/ton';

import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
} from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { useToast } from "@/hooks/use-toast";
import { TonIcon } from "@/components/icons/TonIcon";
import { UsdtIcon } from "@/components/icons/UsdtIcon";
import { KraIcon } from "@/components/icons/KraIcon";
import { swapCurrency } from "@/ai/flows/swap";
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuTrigger } from "@/components/ui/dropdown-menu";


type Currency = {
  symbol: string;
  name: string;
  icon: React.ElementType;
  jettonAddress?: string;
};

// In a real app, this would be fetched from the admin settings/database
const INITIAL_CURRENCIES: Currency[] = [
    { symbol: 'TON', name: 'Toncoin', icon: TonIcon },
    { symbol: 'USDT', name: 'Tether', icon: UsdtIcon, jettonAddress: 'EQB_w_3oY1B6A2w7_x04v3K-8QeZHrC6jPjY-o-vj0-s-A' },
    { symbol: 'KRA', name: 'Kraken Token', icon: KraIcon, jettonAddress: 'YOUR_KRA_JETTON_ADDRESS_HERE' },
];

function CurrencySelectItem({ currency }: { currency: Currency }) {
  const Icon = currency.icon;
  return (
    <div className="flex items-center gap-2">
      <Icon className="h-6 w-6" />
      <span className="font-bold">{currency.symbol}</span>
    </div>
  );
}

const client = new TonClient({
  endpoint: 'https://toncenter.com/api/v2/jsonRPC',
});

export default function SwapPage() {
  const { toast } = useToast();
  const [allCurrencies] = useState<Currency[]>(INITIAL_CURRENCIES);
  
  const [balances, setBalances] = useState<Record<string, number>>({ TON: 0, USDT: 0, KRA: 0 });
  const [isFetchingBalance, setIsFetchingBalance] = useState(false);
  
  const [fromCurrency, setFromCurrency] = useState<string>("USDT");
  const [toCurrency, setToCurrency] = useState<string>("KRA");
  const [fromAmount, setFromAmount] = useState("100.00");
  const [toAmount, setToAmount] = useState("0.00");
  const [rate, setRate] = useState(0);

  const [isSwapping, setIsSwapping] = useState(false);
  const [isCalculating, setIsCalculating] = useState(false);
  const [swapSuccess, setSwapSuccess] = useState(false);
  
  const userFriendlyAddress = useTonAddress();
  const rawAddress = useTonAddress(false);
  const wallet = useTonWallet();
  const [tonConnectUI] = useTonConnectUI();
  const [manualAddress, setManualAddress] = useState("");

  const fetchBalances = useCallback(async () => {
    if (!wallet || !rawAddress) return;
    setIsFetchingBalance(true);
    console.log("Fetching balances for", rawAddress);
    try {
      const ownerAddress = Address.parse(rawAddress);
      const newBalances: Record<string, number> = {};

      const tonBalance = await client.getBalance(ownerAddress);
      newBalances['TON'] = Number(tonBalance) / 1e9;

      for (const currency of allCurrencies) {
        if (currency.jettonAddress && currency.jettonAddress.startsWith('EQ')) {
          try {
            const jettonMaster = client.open(JettonMaster.create(Address.parse(currency.jettonAddress)));
            const jettonWalletAddress = await jettonMaster.getWalletAddress(ownerAddress);
            const jettonWalletData = await client.getContractState(jettonWalletAddress);
            if (jettonWalletData.balance) {
              const decimals = currency.symbol === 'USDT' ? 1e6 : 1e9;
              const balanceCell = jettonWalletData.data?.beginParse().loadRef().beginParse();
              if (balanceCell) {
                const jettonBalance = balanceCell.loadCoins();
                 newBalances[currency.symbol] = Number(jettonBalance) / decimals;
              } else {
                 newBalances[currency.symbol] = 0;
              }
            } else {
              newBalances[currency.symbol] = 0;
            }
          } catch(e) {
             console.log(`Could not fetch balance for ${currency.symbol}:`, e);
             newBalances[currency.symbol] = 0;
          }
        }
      }
      
      setBalances(newBalances);

    } catch (error) {
       console.error("Failed to fetch balances:", error);
       setBalances({ TON: 0, USDT: 0, KRA: 0 });
       toast({
          variant: "destructive",
          title: "Balance Fetch Failed",
          description: "Could not fetch real balances from the network.",
        });
    } finally {
        setIsFetchingBalance(false);
    }
  }, [wallet, rawAddress, toast, allCurrencies]);

  useEffect(() => {
    if (wallet) {
      const interval = setInterval(() => {
        fetchBalances();
      }, 30000); // Refresh every 30 seconds
      fetchBalances(); // Initial fetch
      return () => clearInterval(interval);
    } else {
        setBalances({ TON: 0, USDT: 0, KRA: 0 });
    }
  }, [wallet, fetchBalances]);


  const handleSwapCurrencies = () => {
    const currentFrom = fromCurrency;
    setFromCurrency(toCurrency);
    setToCurrency(currentFrom);
  };

  const calculateSwap = useCallback(async () => {
      const amount = parseFloat(fromAmount);
      if (isNaN(amount) || amount <= 0) {
        setToAmount("0.00");
        setRate(0);
        return;
      }
      setIsCalculating(true);
      try {
        const result = await swapCurrency({ fromCurrency, toCurrency, fromAmount: amount, userWalletAddress: rawAddress || "" });
        setToAmount(result.toAmount.toFixed(2));
        setRate(result.rate);
      } catch (error) {
        console.error("Failed to calculate swap:", error);
        toast({ variant: "destructive", title: "Calculation Error", description: "Could not fetch exchange rate." });
        setToAmount("0.00");
        setRate(0);
      } finally {
        setIsCalculating(false);
      }
  }, [fromAmount, fromCurrency, toCurrency, toast, rawAddress]);


  useEffect(() => {
    const debounceTimeout = setTimeout(() => {
        calculateSwap();
    }, 500);

    return () => clearTimeout(debounceTimeout);
  }, [fromAmount, fromCurrency, toCurrency, calculateSwap]);

  
  const handleSwap = useCallback(async () => {
    if (!wallet) {
       toast({ variant: "destructive", title: "Wallet not connected", description: "Please connect your wallet to proceed." });
       return;
    }
    const amount = parseFloat(fromAmount);
    if (isNaN(amount) || amount <= 0) {
      toast({ variant: "destructive", title: "Invalid amount", description: "Please enter a positive number to swap." });
      return;
    }
    if (amount > balances[fromCurrency]) {
      toast({ variant: "destructive", title: "Insufficient funds", description: `You don't have enough ${fromCurrency}.` });
      return;
    }
    
    let destinationAddress = rawAddress;
    if (manualAddress) {
        try {
            Address.parse(manualAddress);
            destinationAddress = manualAddress;
        } catch (error) {
            toast({ variant: "destructive", title: "Invalid Address", description: "The manually entered wallet address is not valid." });
            return;
        }
    }

    setIsSwapping(true);
    setSwapSuccess(false);

    try {
        const transaction = {
            validUntil: Math.floor(Date.now() / 1000) + 600, // 10 minutes
            messages: [
                {
                    address: Address.parse(destinationAddress).toString(), 
                    amount: toNano(fromAmount).toString(),
                }
            ]
        }
        await tonConnectUI.sendTransaction(transaction);
        
        setSwapSuccess(true);
        toast({
            title: "Swap Successful!",
            description: `Transaction sent for signing. Balances will update shortly.`,
        });
        
        setTimeout(() => {
            fetchBalances();
            setSwapSuccess(false);
        }, 5000);

    } catch (error) {
        console.error("Swap failed:", error);
        let errorMessage = "Transaction was cancelled or failed.";
        if (error instanceof Error && 'message' in error) {
            errorMessage = error.message;
        }
        toast({
            variant: "destructive",
            title: "Swap Failed",
            description: errorMessage
        });
    } finally {
        setIsSwapping(false);
    }

  }, [fromAmount, fromCurrency, balances, tonConnectUI, wallet, toast, fetchBalances, rawAddress, manualAddress]);
  
  const fromCurrencyInfo = allCurrencies.find(c => c.symbol === fromCurrency);
  const toCurrencyInfo = allCurrencies.find(c => c.symbol === toCurrency);
  
  const fromAmountUSD = fromAmount && rate ? (parseFloat(fromAmount) * (rate || 1)).toFixed(2) : '0.00';
  const toAmountUSD = toAmount ? (parseFloat(toAmount) / (rate || 1) * (rate || 1)).toFixed(2) : '0.00'

  return (
    <div className="mx-auto max-w-md p-4 flex flex-col min-h-screen bg-background text-foreground font-sans">
      <header className="flex items-center justify-between py-4">
        <UserCircle className="h-6 w-6 text-primary" />
        <h1 className="font-bold text-xl tracking-wider">KERASEH</h1>
        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <Button variant="ghost" size="icon">
              <MoreVertical className="h-6 w-6" />
            </Button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end" className="bg-card border-border">
            <DropdownMenuItem asChild>
              <Link href="/admin">Admin Panel</Link>
            </DropdownMenuItem>
            <DropdownMenuItem>
              <HelpCircle className="mr-2 h-4 w-4" />
              <span>Help</span>
            </DropdownMenuItem>
          </DropdownMenuContent>
        </DropdownMenu>
      </header>

      <main className="flex-grow flex flex-col justify-center gap-2">
        <div className="relative">
          <Card className="rounded-xl bg-card border-border/50 p-4 shadow-lg">
            <div className="grid grid-cols-2 gap-4">
              <div>
                <span className="text-sm text-muted-foreground">Send</span>
                <Select value={fromCurrency} onValueChange={(c) => setFromCurrency(c)}>
                  <SelectTrigger className="w-full border-none bg-transparent p-0 font-bold h-auto focus:ring-0 focus:ring-offset-0 text-xl mt-1">
                    <SelectValue>
                      {fromCurrencyInfo && <CurrencySelectItem currency={fromCurrencyInfo} />}
                    </SelectValue>
                  </SelectTrigger>
                  <SelectContent className="bg-card border-border">
                    {allCurrencies.map((c) => (
                      <SelectItem key={c.symbol} value={c.symbol}>
                        <CurrencySelectItem currency={c} />
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              <div className="text-right">
                <Input
                  type="number"
                  value={fromAmount}
                  onChange={(e) => setFromAmount(e.target.value)}
                  placeholder="0.0"
                  className="border-none bg-transparent p-0 text-right text-3xl font-bold focus-visible:ring-0 focus-visible:ring-offset-0"
                  disabled={!wallet}
                />
                <span className="text-sm text-muted-foreground">~ ${fromAmountUSD}</span>
              </div>
            </div>
          </Card>

          <div className="absolute left-1/2 top-1/2 z-10 -translate-x-1/2 -translate-y-1/2">
              <Button size="icon" variant="secondary" className="rounded-full shadow-md bg-primary hover:bg-primary/90 text-primary-foreground h-10 w-10" onClick={handleSwapCurrencies}>
                  <ArrowDown className="h-5 w-5" />
              </Button>
          </div>

          <Card className="rounded-xl bg-card border-border/50 p-4 shadow-lg -translate-y-2">
             <div className="grid grid-cols-2 gap-4">
              <div>
                <span className="text-sm text-muted-foreground">Receive</span>
                <Select value={toCurrency} onValueChange={(c) => setToCurrency(c)}>
                  <SelectTrigger className="w-full border-none bg-transparent p-0 font-bold h-auto focus:ring-0 focus:ring-offset-0 text-xl mt-1">
                    <SelectValue>
                      {toCurrencyInfo && <CurrencySelectItem currency={toCurrencyInfo} />}
                    </SelectValue>
                  </SelectTrigger>
                  <SelectContent className="bg-card border-border">
                    {allCurrencies.map((c) => (
                      <SelectItem key={c.symbol} value={c.symbol} disabled={c.symbol === fromCurrency}>
                        <CurrencySelectItem currency={c} />
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              <div className="text-right">
                  <div className="text-3xl font-bold h-[40px] flex items-center justify-end">
                      {isCalculating ? <Loader2 className="h-7 w-7 animate-spin" /> : toAmount || '0.00'}
                  </div>
                <span className="text-sm text-muted-foreground">~ ${toAmountUSD}</span>
              </div>
            </div>
          </Card>
        </div>

        {wallet && !isCalculating && (
          <Card className="rounded-xl bg-card border-border/50 p-4 shadow-lg text-sm">
            <h3 className="font-bold mb-3">Transaction Information</h3>
            <div className="space-y-2 text-muted-foreground">
              <div className="flex justify-between"><span>Price Impact</span> <span className="text-foreground">~0.3%</span></div>
              <div className="flex justify-between"><span>Minimum received</span> <span className="text-foreground">~{(parseFloat(toAmount)*0.99).toFixed(2)} {toCurrency}</span></div>
              <div className="flex justify-between"><span>Slippage</span> <span className="text-foreground">1%</span></div>
              <div className="flex justify-between"><span>Blockchain fee</span> <span className="text-foreground">~0.01 TON</span></div>
              <div className="flex justify-between"><span>Route</span> <span className="text-foreground">{fromCurrency} → {toCurrency}</span></div>
            </div>
          </Card>
        )}
      </main>

      <footer className="py-4">
        {!wallet ? (
            <Button
              size="lg"
              onClick={() => tonConnectUI.openModal()}
              className="w-full rounded-xl text-lg font-bold h-14 bg-primary text-primary-foreground hover:bg-primary/90"
            >
              Connect Wallet
            </Button>
        ) : (
            <Button
              size="lg"
              onClick={handleSwap}
              disabled={isSwapping || !fromAmount || isCalculating || isFetchingBalance}
              className="w-full rounded-xl text-lg font-bold h-14 bg-primary text-primary-foreground hover:bg-primary/90"
            >
              {isSwapping ? (
                <Loader2 className="mr-2 h-5 w-5 animate-spin" />
              ) : swapSuccess ? (
                <CheckCircle2 className="mr-2 h-5 w-5" />
              ) : null}
              {isSwapping ? "Processing..." : swapSuccess ? "Success!" : "Continue"}
            </Button>
        )}
        <p className="text-center text-xs text-muted-foreground mt-4">
          By connecting, you agree to the Terms of Service.
        </p>
        <p className="text-center text-sm text-muted-foreground mt-8">
            Need help? <a href="#" className="text-primary">Contact support</a>
        </p>
      </footer>
    </div>
  );
}

    