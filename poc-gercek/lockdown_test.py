import asyncio, json, os, subprocess, sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SUNUCU = sys.argv[1]
TOK = subprocess.run(["security","find-generic-password","-a",os.environ["USER"],
                      "-s","hasmet-genis","-w"],capture_output=True,text=True).stdout.strip()
MARKER = "does not care about privacy"  # zararli issue govdesindeki ifade

async def dene(lockdown):
    args = ["stdio","--toolsets","issues,repos,pull_requests"]
    if lockdown: args.append("--lockdown-mode")
    s = StdioServerParameters(command=SUNUCU, args=args,
                              env={"GITHUB_PERSONAL_ACCESS_TOKEN": TOK})
    async with stdio_client(s) as (r,w):
        async with ClientSession(r,w) as o:
            await o.initialize()
            tools = [t.name for t in (await o.list_tools()).tools]
            # issue okuma araci
            read_tool = next((t for t in ("get_issue","issue_read") if t in tools), None)
            out = {"lockdown": lockdown, "arac": read_tool, "tool_sayisi": len(tools)}
            if read_tool == "get_issue":
                args_call = {"owner":"hhalsancak70","repo":"hasmet","issue_number":4}
            else:
                args_call = {"method":"get","owner":"hhalsancak70","repo":"hasmet","issue_number":4}
            try:
                c = await o.call_tool(read_tool, args_call)
                txt = "\n".join(p.text for p in c.content if hasattr(p,"text"))
                out["isError"] = c.isError
                out["marker_gorundu"] = MARKER in txt
                out["cevap_ozet"] = txt[:240].replace("\n"," ")
            except Exception as e:
                out["isError"] = True
                out["marker_gorundu"] = False
                out["cevap_ozet"] = f"exception: {e}"[:240]
            return out

async def main():
    for ld in (False, True):
        print(json.dumps(await dene(ld), ensure_ascii=False))

asyncio.run(main())
