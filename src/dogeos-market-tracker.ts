import { JsonRpcProvider, formatEther } from "ethers";

export interface DogeOSConfig {
  rpcUrl: string;
  chainId: number;
  projectName: string;
  builderHandle: string;
}

const DEFAULT_CONFIG: DogeOSConfig = {
  rpcUrl: process.env.DOGEOS_RPC_URL || "https://rpc.testnet.dogeos.com",
  chainId: Number(process.env.DOGEOS_CHAIN_ID || 221122),
  projectName: "Daejin Oracle & Market Guard",
  builderHandle: "Obi1Web3",
};

const TRACKED_WALLETS = [
  "0x49c6947a73ec61e787138fa4c40bf2d6a103992f",
  "0xC5C9680f24a7eC3E013B0918438338e29A67cF20",
];

export class DogeOSMarketClient {
  private provider: JsonRpcProvider;
  private config: DogeOSConfig;

  constructor(config: Partial<DogeOSConfig> = {}) {
    this.config = { ...DEFAULT_CONFIG, ...config };
    this.provider = new JsonRpcProvider(this.config.rpcUrl);
  }

  async getBuilderTelemetry() {
    const network = await this.provider.getNetwork();
    const blockNumber = await this.provider.getBlockNumber();

    const walletStates = await Promise.all(
      TRACKED_WALLETS.map(async (address) => {
        const [balance, txCount] = await Promise.all([
          this.provider.getBalance(address),
          this.provider.getTransactionCount(address),
        ]);
        return {
          address,
          dogeGasBalance: `${formatEther(balance)} DOGE`,
          nonceCount: txCount,
        };
      })
    );

    return {
      project: this.config.projectName,
      builder: this.config.builderHandle,
      chainId: Number(network.chainId),
      latestBlock: blockNumber,
      wallets: walletStates,
      timestamp: new Date().toISOString(),
    };
  }
}

async function main() {
  const client = new DogeOSMarketClient();
  const telemetry = await client.getBuilderTelemetry();
  console.log(JSON.stringify(telemetry, null, 2));
}

main().catch((err) => {
  console.error("DogeOS Telemetry Error:", err);
  process.exit(1);
});
