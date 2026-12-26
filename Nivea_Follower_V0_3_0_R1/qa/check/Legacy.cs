using System.Security.Cryptography;
using System.Text;

// Derived from the verified 0.2.4 ESP (cfd0403a3b2053c67a9e9b207d14cca0c01fc6e5c796b779159b1180fd110112).
// Sort by raw FormID and hash tag, ID, flags, normalized body length and normalized body.
// Only omit fields changed by 0.2.5. Mutagen verifies the new links, fragments and gates separately.
static class Legacy
{
    const string Pin = "D098C8C46286D79E1B9674338C29485F3A61C59E6F32CF92682561F6B380DBD7";
    static string Tag(byte[] bytes, int pos) => Encoding.ASCII.GetString(bytes, pos, 4);
    public static void Validate(byte[] bytes)
    {
        var rows = new SortedDictionary<uint, (string tag, uint flags, byte[] data)>();
        for(int p=0; p<bytes.Length;){
            string type=Tag(bytes,p);
            int size=BitConverter.ToInt32(bytes,p+4);
            if(type=="GRUP"){p+=24;continue;}
            uint id=BitConverter.ToUInt32(bytes,p+12);
            uint flags=BitConverter.ToUInt32(bytes,p+8);
            p+=24;
            if(size<0 || size>bytes.Length-p)throw new InvalidDataException("Invalid SSE record size");
            if(id==0x165a3 || id >> 24 == 1 && (id & 0xffffff)<0xc00)
                rows.Add(id,(type,flags,Normalized(id & 0xffffff,bytes[p..(p+size)])));
            p+=size;
        }
        using var buffer=new MemoryStream();
        using var output=new BinaryWriter(buffer);
        foreach(var (id,r) in rows){
            output.Write(Encoding.ASCII.GetBytes(r.tag));
            output.Write(id); output.Write(r.flags); output.Write(r.data.Length); output.Write(r.data);
        }
        output.Flush();
        if(rows.Count!=87 || Convert.ToHexString(SHA256.HashData(buffer.ToArray()))!=Pin)
            throw new InvalidDataException($"Unexpected 0.2.4 record or FormID change: {rows.Count}, {buffer.Length}, {Convert.ToHexString(SHA256.HashData(buffer.ToArray()))}");
    }

    static byte[] Normalized(uint id, byte[] data)
    {
        if(id is not (0xa33 or 0xa37 or 0x901 or 0x92f or 0xa01 or 0xa2f or 0xa3d or 0xa3e))return data;
        var parts=new List<(string name, byte[] raw)>();
        for(int i=0;i<data.Length;){
            string name=Tag(data,i);
            int next=i+6+BitConverter.ToUInt16(data,i+4);
            parts.Add((name,data[i..next]));
            i=next;
        }
        if(id is 0xa33 or 0xa37){
            if(parts[0].name!="VMAD")throw new InvalidDataException("Missing battle observer");
            parts.RemoveAt(0);
        }else if(id is 0xa3d or 0xa3e){
            if(parts[0].name!="VMAD" || parts.TakeLast(3).Any(p=>p.name!="CTDA"))
                throw new InvalidDataException("Unexpected environmental INFO delta");
            parts.RemoveRange(parts.Count-3,3);
            parts.RemoveAt(0);
        }else{
            var omit=id is 0x901 or 0x92f?"TIFC":"PNAM";
            if (omit=="TIFC") {
                var count=BitConverter.ToUInt32(parts.Single(p=>p.name==omit).raw,6);
                if(count!=(id==0x901 ? 8u : 4u)) throw new InvalidDataException("Unexpected dialogue info count");
            }
            if(parts.RemoveAll(p=>p.name==omit)!=1)throw new InvalidDataException("Expected "+omit);
        }
        return parts.SelectMany(p=>p.raw).ToArray();
    }
}
