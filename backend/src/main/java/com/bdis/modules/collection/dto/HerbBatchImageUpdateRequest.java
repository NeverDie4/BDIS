package com.bdis.modules.collection.dto;

import jakarta.validation.constraints.Size;
import lombok.Data;

@Data
public class HerbBatchImageUpdateRequest {

    private String imageRole;

    private Integer sortOrder;

    @Size(max = 500) private String remark;
}
