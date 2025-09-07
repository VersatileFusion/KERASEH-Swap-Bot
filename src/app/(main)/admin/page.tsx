
'use client';

import { useState } from "react";
import Link from "next/link";
import { Bar, BarChart, ResponsiveContainer, XAxis, YAxis, Tooltip, CartesianGrid } from "recharts";
import { Badge } from "@/components/ui/badge";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { Button } from "@/components/ui/button";
import { MoreHorizontal, Users, UserCheck, UserX, KeyRound, Coins, Trash2, PlusCircle, Eye, EyeOff, Terminal } from "lucide-react";
import { DropdownMenu, DropdownMenuTrigger, DropdownMenuContent, DropdownMenuItem, DropdownMenuLabel, DropdownMenuSeparator } from "@/components/ui/dropdown-menu";
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from "@/components/ui/alert-dialog";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Separator } from "@/components/ui/separator";
import { Textarea } from "@/components/ui/textarea";


type UserStatus = "Active" | "Suspended" | "New";

type User = {
  id: string;
  walletAddress: string;
  tonBalance: number;
  usdtBalance: number;
  kraBalance: number;
  status: UserStatus;
  joinDate: string;
};

type Currency = {
  symbol: string;
  name: string;
  jettonAddress: string;
};

type BotCommand = {
    command: string;
    description: string;
    adminOnly: boolean;
}

const initialUsers: User[] = [
  { id: 'u1', walletAddress: 'EQCD...t3Pu', tonBalance: 125.5, usdtBalance: 5432.1, kraBalance: 10000, status: 'Active', joinDate: '2023-10-26' },
  { id: 'u2', walletAddress: 'EQBv...y7_p', tonBalance: 5.2, usdtBalance: 100.0, kraBalance: 500, status: 'Active', joinDate: '2023-10-25' },
  { id: 'u3', walletAddress: 'EQA0...eG4g', tonBalance: 0, usdtBalance: 10.5, kraBalance: 0, status: 'Suspended', joinDate: '2023-10-24' },
  { id: 'u4', walletAddress: 'EQC5...aF2a', tonBalance: 1050, usdtBalance: 25000, kraBalance: 120000, status: 'Active', joinDate: '2023-10-22' },
  { id: 'u5', walletAddress: 'EQD2...kLpX', tonBalance: 0.5, usdtBalance: 0, kraBalance: 100, status: 'New', joinDate: '2023-10-28' },
  { id: 'u6', walletAddress: 'EQDd...qYvE', tonBalance: 78.9, usdtBalance: 1234.56, kraBalance: 8765, status: 'Active', joinDate: '2023-10-20' },
  { id: 'u7', walletAddress: 'EQA1...bCde', tonBalance: 10.0, usdtBalance: 50.0, kraBalance: 200, status: 'Active', joinDate: '2023-10-28' },
  { id: 'u8', walletAddress: 'EQA2...fGhi', tonBalance: 2.5, usdtBalance: 25.0, kraBalance: 100, status: 'New', joinDate: '2023-10-29' },
];

const initialCurrencies: Currency[] = [
    { symbol: 'TON', name: 'Toncoin', jettonAddress: 'N/A' },
    { symbol: 'USDT', name: 'Tether', jettonAddress: 'EQB_w_3oY1B6A2w7_x04v3K-8QeZHrC6jPjY-o-vj0-s-A' },
];

const initialCommands: BotCommand[] = [
    { command: '/start', description: 'پیام خوشامدگویی و معرفی ربات.', adminOnly: false },
    { command: '/help', description: 'راهنمای استفاده از ربات.', adminOnly: false },
    { command: '/swap', description: 'شروع فرآیند تبدیل ارز.', adminOnly: false },
]

function ApiKeyInput({ label, id, value, onChange, placeholder }: { label: string, id: string, value: string, onChange: (e: React.ChangeEvent<HTMLInputElement>) => void, placeholder?: string }) {
    const [showKey, setShowKey] = useState(false);
    return (
        <div className="space-y-2">
            <Label htmlFor={id}>{label}</Label>
            <div className="flex items-center gap-2">
                <Input
                    id={id}
                    type={showKey ? "text" : "password"}
                    value={value}
                    onChange={onChange}
                    className="font-mono"
                    placeholder={placeholder}
                />
                <Button variant="ghost" size="icon" onClick={() => setShowKey(!showKey)} aria-label={showKey ? "Hide key" : "Show key"}>
                    {showKey ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                </Button>
            </div>
        </div>
    );
}

export default function AdminPage() {
  const [users, setUsers] = useState<User[]>(initialUsers);
  const [currencies, setCurrencies] = useState<Currency[]>(initialCurrencies);
  const [commands, setCommands] = useState<BotCommand[]>(initialCommands);

  const [apiKeys, setApiKeys] = useState({
      telegram: "123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11",
      exchange: "YOUR_EXCHANGE_API_KEY_GOES_HERE"
  });
  const [adminWallet, setAdminWallet] = useState({
      current: "EQC_ADMIN_WALLET_ADDRESS_...",
      new: ""
  });

  const [newCurrency, setNewCurrency] = useState({ symbol: '', name: '', jettonAddress: '' });
  const [newCommand, setNewCommand] = useState({ command: '', description: '', adminOnly: false });

  const [selectedUser, setSelectedUser] = useState<User | null>(null);
  const [dialogAction, setDialogAction] = useState<"suspend" | "activate" | "details" | null>(null);

  const getStatusVariant = (status: User["status"]) => {
    switch (status) {
      case "Active": return "default";
      case "Suspended": return "destructive";
      case "New": return "secondary";
      default: return "outline";
    }
  };

  const handleActionClick = (user: User, action: "suspend" | "activate" | "details") => {
    setSelectedUser(user);
    setDialogAction(action);
  };
  
  const handleConfirmAction = () => {
    if (!selectedUser || !dialogAction) return;
    if (dialogAction === 'suspend' || dialogAction === 'activate') {
        const newStatus = dialogAction === 'suspend' ? 'Suspended' : 'Active';
        setUsers(users.map(u => u.id === selectedUser.id ? { ...u, status: newStatus } : u));
    }
    setSelectedUser(null);
    setDialogAction(null);
  };
  
  const handleCancelAction = () => {
    setSelectedUser(null);
    setDialogAction(null);
  }

  const handleApiKeyChange = (e: React.ChangeEvent<HTMLInputElement>) => {
      setApiKeys(prev => ({ ...prev, [e.target.id]: e.target.value }));
  }

  const handleAdminWalletChange = (e: React.ChangeEvent<HTMLInputElement>) => {
      setAdminWallet(prev => ({ ...prev, new: e.target.value }));
  }

  const handleNewCurrencyChange = (e: React.ChangeEvent<HTMLInputElement>) => {
      setNewCurrency(prev => ({ ...prev, [e.target.name]: e.target.value }));
  }
  
  const handleNewCommandChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => {
      setNewCommand(prev => ({...prev, [e.target.name]: e.target.value }));
  }

  const handleAddCurrency = () => {
      if (newCurrency.symbol && newCurrency.name && newCurrency.jettonAddress) {
          setCurrencies(prev => [...prev, newCurrency]);
          setNewCurrency({ symbol: '', name: '', jettonAddress: '' });
      }
  }

  const handleAddCommand = () => {
      if (newCommand.command && newCommand.description) {
          setCommands(prev => [...prev, {...newCommand, command: newCommand.command.startsWith('/') ? newCommand.command : `/${newCommand.command}`}]);
          setNewCommand({ command: '', description: '', adminOnly: false });
      }
  }

  const handleRemoveCurrency = (symbol: string) => {
      setCurrencies(prev => prev.filter(c => c.symbol !== symbol));
  }

  const handleRemoveCommand = (command: string) => {
      setCommands(prev => prev.filter(c => c.command !== command));
  }
  
  const totalUsers = users.length;
  const activeUsers = users.filter(u => u.status === 'Active' || u.status === 'New').length;
  const suspendedUsers = users.filter(u => u.status === 'Suspended').length;

  const userChartData = users
    .reduce((acc, user) => {
        const date = new Date(user.joinDate).toLocaleDateString('en-CA');
        const found = acc.find(item => item.date === date);
        if (found) {
            found.users++;
        } else {
            acc.push({ date, users: 1 });
        }
        return acc;
    }, [] as { date: string; users: number }[])
    .sort((a, b) => new Date(a.date).getTime() - new Date(b.date).getTime());

  const getDialogContent = () => {
    if (!selectedUser || !dialogAction) return null;
    if (dialogAction === "details") {
      return (
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>User Details</AlertDialogTitle>
            <AlertDialogDescription>Detailed information for user {selectedUser.walletAddress}.</AlertDialogDescription>
          </AlertDialogHeader>
          <div className="text-sm space-y-2">
            <p><strong>Wallet:</strong> <span className="font-mono">{selectedUser.walletAddress}</span></p>
            <p><strong>Joined:</strong> {new Date(selectedUser.joinDate).toLocaleDateString()}</p>
            <p><strong>Status:</strong> <Badge variant={getStatusVariant(selectedUser.status)}>{selectedUser.status}</Badge></p>
            <p><strong>TON Balance:</strong> {selectedUser.tonBalance.toLocaleString()}</p>
            <p><strong>USDT Balance:</strong> {selectedUser.usdtBalance.toLocaleString()}</p>
            <p><strong>KRA Balance:</strong> {selectedUser.kraBalance.toLocaleString()}</p>
          </div>
          <AlertDialogFooter>
            <AlertDialogAction onClick={handleCancelAction}>Close</AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      )
    }
    const title = dialogAction === 'suspend' ? 'Suspend User' : 'Activate User';
    const description = `Are you sure you want to ${dialogAction} user ${selectedUser.walletAddress}?`;
    const actionText = dialogAction === 'suspend' ? 'Yes, Suspend' : 'Yes, Activate';
    return (
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>{title}</AlertDialogTitle>
            <AlertDialogDescription>{description}</AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel onClick={handleCancelAction}>Cancel</AlertDialogCancel>
            <AlertDialogAction onClick={handleConfirmAction}>{actionText}</AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
    )
  }

  return (
    <>
      <div className="flex flex-col gap-4 md:gap-6 p-2 md:p-4 lg:p-8 text-foreground min-h-screen">
        <header className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
          <div className="flex-1">
            <h1 className="font-headline text-2xl md:text-3xl font-bold tracking-tight">Admin Dashboard</h1>
            <p className="text-muted-foreground text-sm md:text-base">Welcome to the control panel for the TON Swap Bot.</p>
          </div>
          <Link href="/" className="w-full sm:w-auto">
            <Button className="w-full sm:w-auto">Go to Swap</Button>
          </Link>
        </header>

        <Tabs defaultValue="dashboard">
          <TabsList className="grid w-full grid-cols-2 sm:grid-cols-3 md:grid-cols-5 gap-1">
            <TabsTrigger value="dashboard" className="text-xs sm:text-sm">Dashboard</TabsTrigger>
            <TabsTrigger value="users" className="text-xs sm:text-sm">Users</TabsTrigger>
            <TabsTrigger value="api" className="text-xs sm:text-sm">API & Admin</TabsTrigger>
            <TabsTrigger value="currencies" className="text-xs sm:text-sm">Currencies</TabsTrigger>
            <TabsTrigger value="commands" className="text-xs sm:text-sm">Commands</TabsTrigger>
          </TabsList>
          
          <TabsContent value="dashboard" className="mt-6">
            <div className="grid gap-4 md:grid-cols-3">
                <Card>
                    <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                        <CardTitle className="text-sm font-medium">Total Users</CardTitle>
                        <Users className="h-4 w-4 text-muted-foreground" />
                    </CardHeader>
                    <CardContent>
                        <div className="text-2xl font-bold">{totalUsers}</div>
                        <p className="text-xs text-muted-foreground">All registered users</p>
                    </CardContent>
                </Card>
                <Card>
                    <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                        <CardTitle className="text-sm font-medium">Active Users</CardTitle>
                        <UserCheck className="h-4 w-4 text-muted-foreground" />
                    </CardHeader>
                    <CardContent>
                        <div className="text-2xl font-bold">{activeUsers}</div>
                        <p className="text-xs text-muted-foreground">Users able to perform swaps</p>
                    </CardContent>
                </Card>
                <Card>
                    <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                        <CardTitle className="text-sm font-medium">Suspended Users</CardTitle>
                        <UserX className="h-4 w-4 text-muted-foreground" />
                    </CardHeader>
                    <CardContent>
                        <div className="text-2xl font-bold">{suspendedUsers}</div>
                         <p className="text-xs text-muted-foreground">Users with restricted access</p>
                    </CardContent>
                </Card>
            </div>
            <div className="mt-4">
                <Card>
                  <CardHeader>
                    <CardTitle>User Growth</CardTitle>
                    <CardDescription>Number of new users joining per day.</CardDescription>
                  </CardHeader>
                  <CardContent className="pl-2">
                    <ResponsiveContainer width="100%" height={300}>
                      <BarChart data={userChartData}>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="date" stroke="#888888" fontSize={12} tickLine={false} axisLine={false} />
                        <YAxis stroke="#888888" fontSize={12} tickLine={false} axisLine={false} allowDecimals={false} />
                         <Tooltip contentStyle={{ backgroundColor: 'hsl(var(--background))', borderColor: 'hsl(var(--border))' }} />
                        <Bar dataKey="users" fill="hsl(var(--primary))" radius={[4, 4, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </CardContent>
                </Card>
            </div>
          </TabsContent>

          <TabsContent value="users" className="mt-4 md:mt-6">
            <Card>
              <CardHeader>
                <CardTitle>All Users</CardTitle>
                <CardDescription>A list of all users in the system.</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="overflow-x-auto">
                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead className="min-w-[120px]">Wallet Address</TableHead>
                        <TableHead className="min-w-[80px]">Status</TableHead>
                        <TableHead className="min-w-[100px] hidden sm:table-cell">Joined</TableHead>
                        <TableHead className="text-right min-w-[80px]">Actions</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      {users.map((user) => (
                        <TableRow key={user.id}>
                          <TableCell className="font-medium font-mono text-xs sm:text-sm py-2">
                            <div className="truncate max-w-[120px]">{user.walletAddress}</div>
                          </TableCell>
                          <TableCell className="py-2">
                            <Badge variant={getStatusVariant(user.status)} className="text-xs">
                              {user.status}
                            </Badge>
                          </TableCell>
                          <TableCell className="py-2 text-muted-foreground text-xs hidden sm:table-cell">
                            {user.joinDate}
                          </TableCell>
                          <TableCell className="text-right py-2">
                            <DropdownMenu>
                              <DropdownMenuTrigger asChild>
                                <Button variant="ghost" size="icon" className="h-8 w-8">
                                  <MoreHorizontal className="h-4 w-4" />
                                  <span className="sr-only">User Actions</span>
                                </Button>
                              </DropdownMenuTrigger>
                              <DropdownMenuContent align="end">
                                <DropdownMenuLabel>Actions</DropdownMenuLabel>
                                <DropdownMenuSeparator />
                                <DropdownMenuItem onClick={() => handleActionClick(user, "details")}>
                                  View Details
                                </DropdownMenuItem>
                                {user.status !== 'Suspended' && (
                                  <DropdownMenuItem onClick={() => handleActionClick(user, "suspend")}>
                                    Suspend User
                                  </DropdownMenuItem>
                                )}
                                {user.status === 'Suspended' && (
                                  <DropdownMenuItem onClick={() => handleActionClick(user, "activate")}>
                                    Activate User
                                  </DropdownMenuItem>
                                )}
                              </DropdownMenuContent>
                            </DropdownMenu>
                          </TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </div>
              </CardContent>
            </Card>
          </TabsContent>
          
          <TabsContent value="api" className="mt-6">
            <Card>
                <CardHeader>
                    <CardTitle>API & Admin Settings</CardTitle>
                    <CardDescription>Configure API keys and administrative settings.</CardDescription>
                </CardHeader>
                <CardContent className="space-y-8">
                    <div className="space-y-6">
                        <h3 className="text-lg font-medium">API Keys</h3>
                        <ApiKeyInput label="Telegram Bot Token" id="telegram" value={apiKeys.telegram} onChange={handleApiKeyChange} />
                        <ApiKeyInput label="Exchange API Key" id="exchange" value={apiKeys.exchange} onChange={handleApiKeyChange} />
                    </div>
                    <Separator />
                    <div className="space-y-4">
                        <h3 className="text-lg font-medium">Admin Wallet Management</h3>
                        <div>
                            <Label>Current Admin Wallet</Label>
                            <p className="text-sm text-muted-foreground font-mono">{adminWallet.current}</p>
                        </div>
                        <div className="space-y-2">
                            <Label htmlFor="newAdminWallet">New Admin Wallet Address</Label>
                            <div className="flex items-center gap-2">
                                <Input id="newAdminWallet" value={adminWallet.new} onChange={handleAdminWalletChange} placeholder="Enter new admin wallet address (EQ...)" />
                                <Button>Change Wallet</Button>
                            </div>
                        </div>
                    </div>
                </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="currencies" className="mt-4 md:mt-6">
            <Card>
                <CardHeader>
                    <CardTitle>Currency Management</CardTitle>
                    <CardDescription>Manage the list of swappable currencies.</CardDescription>
                </CardHeader>
                <CardContent>
                    <div className="overflow-x-auto">
                        <Table>
                            <TableHeader>
                                <TableRow>
                                    <TableHead className="min-w-[80px]">Symbol</TableHead>
                                    <TableHead className="min-w-[120px]">Name</TableHead>
                                    <TableHead className="min-w-[200px] hidden sm:table-cell">Jetton Address</TableHead>
                                    <TableHead className="text-right min-w-[80px]">Actions</TableHead>
                                </TableRow>
                            </TableHeader>
                            <TableBody>
                                {currencies.map((currency) => (
                                    <TableRow key={currency.symbol}>
                                        <TableCell className="font-bold text-sm">{currency.symbol}</TableCell>
                                        <TableCell className="text-sm">{currency.name}</TableCell>
                                        <TableCell className="font-mono text-xs hidden sm:table-cell">
                                            <div className="truncate max-w-[200px]">{currency.jettonAddress}</div>
                                        </TableCell>
                                        <TableCell className="text-right">
                                            <Button 
                                                variant="ghost" 
                                                size="icon" 
                                                onClick={() => handleRemoveCurrency(currency.symbol)} 
                                                disabled={currency.symbol === 'TON'}
                                                className="h-8 w-8"
                                            >
                                                <Trash2 className="h-4 w-4 text-destructive" />
                                            </Button>
                                        </TableCell>
                                    </TableRow>
                                ))}
                            </TableBody>
                        </Table>
                    </div>
                    <Separator className="my-4 md:my-6" />
                    <div className="space-y-4">
                        <h3 className="text-lg font-medium">Add New Currency</h3>
                        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 items-end">
                            <div className="space-y-2">
                                <Label htmlFor="symbol" className="text-sm">Symbol</Label>
                                <Input 
                                    id="symbol" 
                                    name="symbol" 
                                    value={newCurrency.symbol} 
                                    onChange={handleNewCurrencyChange} 
                                    placeholder="e.g., KRA" 
                                    className="text-sm"
                                />
                            </div>
                            <div className="space-y-2">
                                <Label htmlFor="name" className="text-sm">Name</Label>
                                <Input 
                                    id="name" 
                                    name="name" 
                                    value={newCurrency.name} 
                                    onChange={handleNewCurrencyChange} 
                                    placeholder="e.g., Kraken Token" 
                                    className="text-sm"
                                />
                            </div>
                            <div className="space-y-2 sm:col-span-2 lg:col-span-1">
                                <Label htmlFor="jettonAddress" className="text-sm">Jetton Address</Label>
                                <Input 
                                    id="jettonAddress" 
                                    name="jettonAddress" 
                                    value={newCurrency.jettonAddress} 
                                    onChange={handleNewCurrencyChange} 
                                    placeholder="EQ..." 
                                    className="text-sm"
                                />
                            </div>
                            <div className="sm:col-span-2 lg:col-span-1">
                                <Button onClick={handleAddCurrency} className="w-full text-sm">
                                    <PlusCircle className="mr-2 h-4 w-4" /> Add Currency
                                </Button>
                            </div>
                        </div>
                    </div>
                </CardContent>
            </Card>
          </TabsContent>
          
          <TabsContent value="commands" className="mt-4 md:mt-6">
            <Card>
                <CardHeader>
                    <CardTitle>Command Management</CardTitle>
                    <CardDescription>Manage custom commands for the Telegram bot.</CardDescription>
                </CardHeader>
                <CardContent>
                    <div className="overflow-x-auto">
                        <Table>
                            <TableHeader>
                                <TableRow>
                                    <TableHead className="min-w-[120px]">Command</TableHead>
                                    <TableHead className="min-w-[200px] hidden sm:table-cell">Description</TableHead>
                                    <TableHead className="min-w-[100px]">Admin Only</TableHead>
                                    <TableHead className="text-right min-w-[80px]">Actions</TableHead>
                                </TableRow>
                            </TableHeader>
                            <TableBody>
                                {commands.map((cmd) => (
                                    <TableRow key={cmd.command}>
                                        <TableCell className="font-mono font-bold text-sm">{cmd.command}</TableCell>
                                        <TableCell className="text-sm hidden sm:table-cell">
                                            <div className="truncate max-w-[200px]">{cmd.description}</div>
                                        </TableCell>
                                        <TableCell>
                                            {cmd.adminOnly ? (
                                                <Badge variant="secondary" className="text-xs">Yes</Badge>
                                            ) : (
                                                <span className="text-xs text-muted-foreground">No</span>
                                            )}
                                        </TableCell>
                                        <TableCell className="text-right">
                                            <Button 
                                                variant="ghost" 
                                                size="icon" 
                                                onClick={() => handleRemoveCommand(cmd.command)} 
                                                disabled={['/start', '/help'].includes(cmd.command)}
                                                className="h-8 w-8"
                                            >
                                                <Trash2 className="h-4 w-4 text-destructive" />
                                            </Button>
                                        </TableCell>
                                    </TableRow>
                                ))}
                            </TableBody>
                        </Table>
                    </div>
                    <Separator className="my-4 md:my-6" />
                    <div className="space-y-4">
                        <h3 className="text-lg font-medium">Add New Command</h3>
                        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 items-start">
                            <div className="space-y-2">
                                <Label htmlFor="command" className="text-sm">Command</Label>
                                <Input 
                                    id="command" 
                                    name="command" 
                                    value={newCommand.command} 
                                    onChange={handleNewCommandChange} 
                                    placeholder="/new_command" 
                                    className="text-sm"
                                />
                            </div>
                            <div className="space-y-2 lg:col-span-2">
                                <Label htmlFor="description" className="text-sm">Description</Label>
                                <Textarea 
                                    id="description" 
                                    name="description" 
                                    value={newCommand.description} 
                                    onChange={handleNewCommandChange} 
                                    placeholder="What this command does..." 
                                    className="text-sm min-h-[80px]"
                                />
                            </div>
                        </div>
                        <div className="flex justify-end">
                            <Button onClick={handleAddCommand} className="text-sm">
                                <PlusCircle className="mr-2 h-4 w-4" /> Add Command
                            </Button>
                        </div>
                    </div>
                </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
      <AlertDialog open={!!dialogAction} onOpenChange={(open) => !open && handleCancelAction()}>
        {getDialogContent()}
      </AlertDialog>
    </>
  );
}

    